use std::{
    env, fs,
    net::Ipv4Addr,
    process::{Command, ExitCode},
};

fn os(s: &str) -> String {
    let get = |key: &str| {
        s.lines()
            .filter_map(|l| l.split_once('='))
            .find(|(k, _)| *k == key)
            .map(|(_, v)| v.trim_matches(['"', '\'']))
            .unwrap_or("")
    };
    let pretty = get("PRETTY_NAME");
    if pretty.is_empty() {
        format!("{} {}", get("NAME"), get("VERSION_ID"))
            .trim()
            .to_owned()
    } else {
        pretty.into()
    }
}

fn redact(s: &str) -> String {
    let host = fs::read_to_string("/proc/sys/kernel/hostname")
        .or_else(|_| fs::read_to_string("/etc/hostname"))
        .unwrap_or_default();
    redact_for(s, host.trim())
}
fn redact_for(s: &str, host: &str) -> String {
    let users: Vec<_> = ["USER", "LOGNAME", "SUDO_USER"]
        .iter()
        .filter_map(|k| env::var(k).ok())
        .filter(|u| !u.is_empty())
        .collect();
    let mut out = String::new();
    let mut rest = s;
    let mut boundary = true;
    while let Some(c) = rest.chars().next() {
        if let Some(tail) = rest.strip_prefix("-----BEGIN ") {
            if let Some((label, _)) = tail.split_once("-----") {
                if label.ends_with("PRIVATE KEY") {
                    out.push_str("<KEY>");
                    rest = tail
                        .split_once(&format!("-----END {label}-----"))
                        .map_or("", |(_, r)| r);
                    continue;
                }
            }
        }
        if let Some(tail) = rest
            .strip_prefix("/home/")
            .or_else(|| rest.strip_prefix("/Users/"))
        {
            out.push_str("<HOME>");
            rest = tail.trim_start_matches(|x: char| x != '/' && !x.is_whitespace());
            continue;
        }
        if boundary
            && [
                "sk-",
                "ghp_",
                "github_pat_",
                "gho_",
                "ghs_",
                "AKIA",
                "xoxb-",
                "xoxa-",
                "xoxp-",
                "xoxr-",
                "xoxs-",
            ]
            .iter()
            .any(|p| rest.starts_with(p))
        {
            out.push_str("<SECRET>");
            rest = rest.trim_start_matches(|x: char| !x.is_whitespace());
            continue;
        }
        if let Some(tail) = rest.strip_prefix("://") {
            if let Some((credentials, after)) = tail.split_once('@') {
                if credentials.contains(':')
                    && !credentials.contains(|x: char| x.is_whitespace() || "/?#".contains(x))
                {
                    out.push_str("://<REDACTED>@");
                    rest = after;
                    continue;
                }
            }
        }
        if boundary {
            let word = rest.split(char::is_whitespace).next().unwrap_or("");
            if word.eq_ignore_ascii_case("bearer") {
                let value = rest[word.len()..].trim_start_matches([' ', '\t']);
                if value.len() < rest.len() - word.len()
                    && !value.is_empty()
                    && !value.starts_with('\n')
                {
                    out.push_str("Bearer <REDACTED>");
                    rest = value.trim_start_matches(|x: char| !x.is_whitespace());
                    continue;
                }
            }
            if let Some((key, _)) = word.split_once('=') {
                let lower = key.to_ascii_lowercase();
                if ["password", "pass", "secret", "api_key", "api-key", "token"]
                    .iter()
                    .any(|name| {
                        lower == *name
                            || lower
                                .strip_suffix(name)
                                .is_some_and(|prefix| prefix.ends_with(['_', '-']))
                    })
                {
                    out.push_str(key);
                    out.push_str("=<REDACTED>");
                    rest = rest[key.len() + 1..].trim_start_matches(|x: char| !x.is_whitespace());
                    continue;
                }
            }
            let matches = |name: &str| {
                !name.is_empty()
                    && rest.strip_prefix(name).is_some_and(|tail| {
                        !tail.starts_with(|x: char| x.is_alphanumeric() || x == '_')
                    })
            };
            if !host.eq_ignore_ascii_case("localhost") && matches(host) {
                out.push_str("<HOST>");
                rest = &rest[host.len()..];
                continue;
            }
            if let Some(user) = users.iter().find(|u| matches(u)) {
                out.push_str("<USER>");
                rest = &rest[user.len()..];
                continue;
            }
        }
        if c.is_ascii_digit() {
            let n = rest
                .bytes()
                .take_while(|b| b.is_ascii_digit() || *b == b'.')
                .count();
            let ip = rest[..n].trim_end_matches('.');
            if ip.parse::<Ipv4Addr>().is_ok_and(|a| a.is_loopback()) {
                out.push_str(ip);
                rest = &rest[ip.len()..];
                continue;
            }
            if ip.parse::<Ipv4Addr>().is_ok_and(|a| !a.is_loopback()) {
                out.push_str("<IP>");
                rest = &rest[ip.len()..];
                continue;
            }
        }
        boundary = !c.is_alphanumeric() && c != '_';
        out.push(c);
        rest = &rest[c.len_utf8()..];
    }
    out
}

fn quote(s: &str) -> String {
    use std::fmt::Write;
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' | '\\' => {
                out.push('\\');
                out.push(c);
            }
            '\0'..='\u{1f}' => write!(out, "\\u{:04x}", u32::from(c)).unwrap(),
            _ => out.push(c),
        }
    }
    out.push('"');
    out
}

fn system_state(result: Option<(bool, &str)>) -> String {
    result
        .map(|(_, stdout)| stdout.trim())
        .filter(|state| !state.is_empty())
        .unwrap_or("unknown")
        .into()
}

fn failed_units(result: Option<(bool, &str)>) -> String {
    let Some((true, rows)) = result else {
        return "unknown".into();
    };
    if rows.trim().is_empty() {
        return "none".into();
    }
    rows.lines()
        .filter_map(|line| {
            let columns: Vec<_> = line.split_whitespace().take(4).collect();
            (columns.len() == 4).then(|| columns.join(" "))
        })
        .collect::<Vec<_>>()
        .join("\n")
}

fn report(json: bool) -> String {
    let read = |p| fs::read_to_string(p).unwrap_or_default();
    let systemctl = |args: &[&str]| {
        Command::new("systemctl")
            .args(["--no-pager", "--no-ask-password"])
            .args(args)
            .output()
            .ok()
            .map(|o| {
                (
                    o.status.success(),
                    String::from_utf8_lossy(&o.stdout).into_owned(),
                )
            })
    };
    let state = systemctl(&["is-system-running"]);
    let failed = systemctl(&["--failed", "--no-legend", "--plain"]);
    let state = system_state(state.as_ref().map(|(ok, text)| (*ok, text.as_str())));
    let failed = failed_units(failed.as_ref().map(|(ok, text)| (*ok, text.as_str())));
    let fields = [
        ("os", os(&read("/etc/os-release"))),
        ("version", read("/proc/version")),
        ("meminfo", read("/proc/meminfo")),
        ("cpuinfo", read("/proc/cpuinfo")),
        (
            "system",
            fs::read_link("/nix/var/nix/profiles/system")
                .map(|p| p.display().to_string())
                .unwrap_or_default(),
        ),
        ("system_state", state),
        ("failed_units", failed),
    ];
    let lines = fields.map(|(key, v)| {
        let value = if v.trim().is_empty() {
            "unknown".into()
        } else {
            redact(v.trim())
        };
        if json {
            format!("\"{key}\":{}", quote(&value))
        } else {
            format!("{key}: {value}")
        }
    });
    if json {
        format!("{{{}}}\n", lines.join(","))
    } else {
        lines.join("\n") + "\n"
    }
}

fn destination(path: Option<&str>) -> Result<Option<&str>, &'static str> {
    match path {
        None | Some("-") => Ok(None),
        Some(p) if p.starts_with('-') => Err("option-like path rejected"),
        _ => Ok(path),
    }
}
fn main() -> ExitCode {
    let args: Vec<_> = env::args().skip(1).collect();
    match args.as_slice() {
        [flag] if flag == "--help" => println!(
            "Usage: ouros-doctor --help | --version | --report [PATH] | --report-json [PATH]"
        ),
        [flag] if flag == "--version" => println!("ouros-doctor {}", env!("CARGO_PKG_VERSION")),
        [flag, ..] if args.len() <= 2 && matches!(flag.as_str(), "--report" | "--report-json") => {
            match destination(args.get(1).map(String::as_str)) {
                Ok(path) => {
                    let data = report(flag == "--report-json");
                    if let Some(p) = path {
                        if let Err(e) = fs::write(p, data) {
                            eprintln!("{e}");
                            return ExitCode::FAILURE;
                        }
                    } else {
                        print!("{data}");
                    }
                }
                Err(e) => {
                    eprintln!("{e}");
                    return ExitCode::from(2);
                }
            }
        }
        _ => {
            eprintln!("invalid arguments, see --help");
            return ExitCode::from(2);
        }
    }
    ExitCode::SUCCESS
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn system_state_preserves_degraded_status() {
        assert_eq!(system_state(Some((false, "degraded\n"))), "degraded");
        assert_eq!(system_state(None), "unknown");
    }

    #[test]
    fn failed_units_distinguishes_empty_output_from_failure() {
        assert_eq!(failed_units(Some((true, ""))), "none");
        assert_eq!(failed_units(Some((false, ""))), "unknown");
        assert_eq!(
            failed_units(Some((true, "demo.service loaded failed failed Demo"))),
            "demo.service loaded failed failed"
        );
    }

    #[test]
    fn release() {
        assert_eq!(os("ANSI_COLOR=1\nPRETTY_NAME=\"My OS\""), "My OS");
        assert_eq!(os("NAME=OS\nVERSION_ID=2"), "OS 2");
    }
    #[test]
    fn secrets() {
        for token in [
            "sk-test",
            "ghp_x",
            "github_pat_x",
            "gho_x",
            "ghs_x",
            "AKIA123",
            "xoxb-a",
            "xoxa-a",
            "xoxp-a",
            "xoxr-a",
            "xoxs-a",
            "-----BEGIN RSA PRIVATE KEY-----\ndata\n-----END RSA PRIVATE KEY-----",
        ] {
            assert_eq!(
                redact(token),
                if token.starts_with("-----") {
                    "<KEY>"
                } else {
                    "<SECRET>"
                }
            );
        }
        assert_eq!(redact_for("node42 node42abc --password=hunter2 --api-key=abc DB_PASS=x Bearer secret123 postgres://u:pw@host","node42"),"<HOST> node42abc --password=<REDACTED> --api-key=<REDACTED> DB_PASS=<REDACTED> Bearer <REDACTED> postgres://<REDACTED>@host");
        assert_eq!(redact_for("localhost", "localhost"), "localhost");
        assert_eq!(
            redact("/home/alice/a /Users/bob/b 10.0.0.1 127.0.0.1"),
            "<HOME>/a <HOME>/b <IP> 127.0.0.1"
        );
    }
    #[test]
    fn units() {
        let names = "dev-disk-by-uuid.swap systemd-ask-password-wall.service";
        assert_eq!(redact(names), names);
    }
    #[test]
    fn json() {
        assert_eq!(quote("\n\"\\"), "\"\\u000a\\\"\\\\\"");
        let data = report(true);
        assert!(data.starts_with('{') && data.ends_with("}\n"));
        for key in [
            "os",
            "version",
            "meminfo",
            "cpuinfo",
            "system",
            "system_state",
            "failed_units",
        ] {
            assert!(data.contains(&format!("\"{key}\":\"")));
        }
    }
    #[test]
    fn paths() {
        assert!(destination(Some("--help")).is_err());
        assert!(destination(Some("-x")).is_err());
        assert_eq!(destination(Some("-")), Ok(None));
    }
}
