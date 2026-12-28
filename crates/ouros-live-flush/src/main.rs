use std::{
    env, fs,
    io::{Read, Write},
    net::TcpStream,
    path::{Path, PathBuf},
    process::{Command, ExitCode, Stdio},
    time::{Duration, Instant, SystemTime, UNIX_EPOCH},
};
const COMMANDS: [&str; 6] = [
    "ouros-utcp-export",
    "ouros-grade --help",
    "ouros-release-attest --help",
    "ouros-vm verify --list-host-tests",
    "ouros-tracker --help",
    "ouros-provision --help",
];
const ROUTES: [&str; 4] = [
    "GET /.well-known/utcp.json",
    "GET /api/grade",
    "GET /api/health/layered",
    "POST /memory/recall",
];
const SKIP: &str = "skip: binary not installed";
struct Options {
    dry: bool,
    compact: bool,
    dir: PathBuf,
    receipt: Option<PathBuf>,
}
fn parse(mut args: impl Iterator<Item = String>) -> Result<Options, String> {
    let mut o = Options {
        dry: false,
        compact: false,
        dir: "/run/current-system/sw/bin".into(),
        receipt: None,
    };
    while let Some(flag) = args.next() {
        match flag.as_str() {
            "--dry-run" => o.dry = true,
            "--json" => o.compact = true,
            "--bin-dir" | "--write-receipt" => {
                let path = args
                    .next()
                    .filter(|s| !s.is_empty() && !s.starts_with("--"))
                    .ok_or_else(|| format!("{flag} requires PATH"))?;
                if flag == "--bin-dir" {
                    let bin_dir = PathBuf::from(&path);
                    o.dir = std::fs::canonicalize(&bin_dir)
                        .map_err(|e| format!("--bin-dir {path}: {e}"))?;
                } else {
                    o.receipt = Some(path.into())
                }
            }
            _ => return Err(format!("unknown option {flag}")),
        }
    }
    Ok(o)
}
fn quote(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' => out.push_str("\\\""),
            '\\' => out.push_str("\\\\"),
            '\n' => out.push_str("\\n"),
            '\r' => out.push_str("\\r"),
            '\t' => out.push_str("\\t"),
            '\0'..='\x1f' => out.push_str(&format!("\\u{:04x}", u32::from(c))),
            _ => out.push(c),
        }
    }
    out.push('"');
    out
}
fn command(dir: &Path, key: &str) -> String {
    let mut words = key.split_whitespace();
    let name = words.next().unwrap();
    let units = name == "systemctl";
    let bin = if units {
        PathBuf::from(name)
    } else {
        dir.join(name)
    };
    if !units && !bin.is_file() {
        return SKIP.into();
    }
    let mut cmd = Command::new(bin);
    cmd.args(words)
        .current_dir("/tmp")
        .stdin(Stdio::null())
        .stderr(Stdio::null())
        .stdout(Stdio::null());
    if units {
        cmd.args(["--no-legend", "--plain", "--no-pager"])
            .stdout(Stdio::piped());
    }
    let mut child = match cmd.spawn() {
        Ok(c) => c,
        Err(e) => return e.to_string(),
    };
    let output = child.stdout.take().map(|pipe| {
        std::thread::spawn(move || {
            std::io::BufReader::new(pipe)
                .bytes()
                .any(|b| b.map_or(true, |v| !v.is_ascii_whitespace()))
        })
    });
    let deadline = Instant::now() + Duration::from_secs(if units { 15 } else { 60 });
    loop {
        match child.try_wait() {
            Ok(Some(status)) if !status.success() => return status.to_string(),
            Ok(Some(_)) => {
                return if output.is_some_and(|t| t.join().unwrap_or(true)) {
                    "failed units present"
                } else {
                    "pass"
                }
                .into()
            }
            Ok(None) if Instant::now() < deadline => std::thread::sleep(Duration::from_millis(5)),
            result => {
                let _ = child.kill();
                let _ = child.wait();
                return result
                    .err()
                    .map_or_else(|| "timeout".into(), |e| e.to_string());
            }
        }
    }
}
fn probe(key: &str) -> Result<String, String> {
    let post = key.starts_with("POST");
    let port = if post {
        "OUROS_HYBRID_PORT"
    } else {
        "OUROS_DASHBOARD_PORT"
    };
    let port = env::var(port)
        .map_err(|_| format!("{port} required"))?
        .parse::<u16>()
        .map_err(|e| e.to_string())?;
    let timeout = Duration::from_secs(10);
    let mut socket = TcpStream::connect_timeout(&([127, 0, 0, 1], port).into(), timeout)
        .map_err(|e| e.to_string())?;
    socket
        .set_read_timeout(Some(timeout))
        .and_then(|()| socket.set_write_timeout(Some(timeout)))
        .map_err(|e| e.to_string())?;
    let body = if post { r#"{"query":"ouros"}"# } else { "" };
    write!(socket,"{key} HTTP/1.1\r\nHost: 127.0.0.1:{port}\r\nConnection: close\r\nContent-Type: application/json\r\nContent-Length: {}\r\n\r\n{body}",body.len()).map_err(|e|e.to_string())?;
    let mut response = String::new();
    socket
        .take(8388608)
        .read_to_string(&mut response)
        .map_err(|e| e.to_string())?;
    let (headers, data) = response
        .split_once("\r\n\r\n")
        .ok_or("invalid HTTP response")?;
    let status = headers.split_whitespace().nth(1).ok_or("missing status")?;
    if status == "404" && ROUTES[..2].contains(&key) {
        return Ok("skip: route not installed".into());
    }
    if !status.starts_with('2') {
        return Err(format!("HTTP {status}"));
    }
    let data = data.trim();
    if !(data.starts_with('{') && data.ends_with('}')
        || data.starts_with('[') && data.ends_with(']'))
    {
        return Err("invalid JSON response".into());
    }
    Ok("pass".into())
}
fn report(o: &Options) -> (bool, String) {
    let mut ok = true;
    let mut fields = Vec::new();
    for key in COMMANDS
        .into_iter()
        .chain(ROUTES)
        .chain(["systemctl --failed"])
    {
        let state = if o.dry {
            "planned".into()
        } else if ROUTES.contains(&key) {
            probe(key).unwrap_or_else(|e| e)
        } else {
            command(&o.dir, key)
        };
        ok &= matches!(
            state.as_str(),
            "planned" | "pass" | SKIP | "skip: route not installed"
        );
        fields.push(format!("{}: {}", quote(key), quote(&state)));
    }
    let separator = if o.compact { ", " } else { ",\n    " };
    let checks = fields.join(separator);
    let dry = o.dry;
    let json = if o.compact {
        format!(r#"{{"ok": {ok}, "dry_run": {dry}, "checks": {{{checks}}}}}"#)
    } else {
        format!(
            "{{\n  \"ok\": {ok},\n  \"dry_run\": {dry},\n  \"checks\": {{\n    {checks}\n  }}\n}}"
        )
    };
    (ok, json)
}
fn receipt(path: &Path, json: &str) -> std::io::Result<()> {
    let generation = fs::canonicalize("/run/current-system")
        .map_or_else(|_| "unknown".into(), |p| p.display().to_string());
    let now = SystemTime::now()
        .duration_since(UNIX_EPOCH)
        .unwrap()
        .as_secs();
    let mut days = now / 86400;
    let mut year = 1970;
    let leap = |y: u64| y.is_multiple_of(4) && (!y.is_multiple_of(100) || y.is_multiple_of(400));
    while days >= 365 + u64::from(leap(year)) {
        days -= 365 + u64::from(leap(year));
        year += 1;
    }
    let mut month = 1;
    for length in [
        31,
        28 + u64::from(leap(year)),
        31,
        30,
        31,
        30,
        31,
        31,
        30,
        31,
        30,
        31,
    ] {
        if days < length {
            break;
        }
        days -= length;
        month += 1;
    }
    let timestamp = format!(
        "{year}-{month:02}-{:02}T{:02}:{:02}:{:02}+00:00",
        days + 1,
        now / 3600 % 24,
        now / 60 % 60,
        now % 60
    );
    let mut temp = path.as_os_str().to_owned();
    temp.push(format!(".{}.tmp", std::process::id()));
    let mut file = fs::File::create_new(&temp)?;
    writeln!(
        file,
        "{{\"active_generation\": {}, \"timestamp\": \"{timestamp}\", {}",
        quote(&generation),
        &json[1..]
    )?;
    file.sync_all()?;
    fs::rename(temp, path)
}
fn main() -> ExitCode {
    if env::args()
        .skip(1)
        .any(|arg| matches!(arg.as_str(), "--help" | "-h"))
    {
        println!(
            "Usage: ouros-live-flush [--dry-run] [--json] [--bin-dir PATH] [--write-receipt PATH]"
        );
        return ExitCode::SUCCESS;
    }
    let o = match parse(env::args().skip(1)) {
        Ok(o) => o,
        Err(e) => {
            eprintln!("{e}");
            return ExitCode::from(2);
        }
    };
    let (ok, json) = report(&o);
    if let Some(path) = o.receipt {
        if let Err(e) = receipt(&path, &json) {
            eprintln!("{e}");
            return ExitCode::FAILURE;
        }
    }
    println!("{json}");
    ExitCode::from(u8::from(!ok))
}
#[cfg(test)]
mod tests {
    use super::*;
    #[test]
    fn flags() {
        let o = parse(
            [
                "--bin-dir",
                "/tmp",
                "--write-receipt",
                "r",
                "--json",
                "--dry-run",
            ]
            .map(String::from)
            .into_iter(),
        )
        .unwrap();
        assert!(o.dry && o.compact);
        assert_eq!(o.dir, Path::new("/tmp"));
        assert_eq!(o.receipt.unwrap(), Path::new("r"));
        for flag in ["--unknown", "--bin-dir", "--write-receipt"] {
            assert!(parse([flag.to_string()].into_iter()).is_err())
        }
    }
    #[test]
    fn relative_bin_dir() {
        let o = parse(["--bin-dir", "."].map(String::from).into_iter()).unwrap();
        assert_eq!(o.dir, env::current_dir().unwrap());
    }
    #[test]
    fn planned() {
        let o = parse(["--dry-run", "--json"].map(String::from).into_iter()).unwrap();
        let (ok, json) = report(&o);
        assert!(ok);
        assert!(json.starts_with(r#"{"ok": true, "dry_run": true, "checks": {"#));
        assert_eq!(json.matches("\"planned\"").count(), 11);
    }
    #[test]
    fn escape() {
        assert_eq!(quote("é\0\n\"\\"), r#""é\u0000\n\"\\""#)
    }
    #[test]
    fn missing() {
        assert_eq!(command(Path::new("/dev/null"), COMMANDS[0]), SKIP)
    }
}
