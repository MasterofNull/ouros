use std::{
    collections::{BTreeMap, BTreeSet},
    net::Ipv4Addr,
    path::Path,
};
#[derive(Default, Debug)]
pub struct Flow {
    pub binary: String,
    pub pid: u64,
    pub uid: u64,
    pub dst_ip: String,
    pub dst_host: String,
    pub dst_port: u16,
    pub action: String,
    pub bytes_out: u64,
    pub path: String,
    pub timestamp: String,
    pub is_external: bool,
    pub state: String,
}
#[must_use]
pub fn quote(s: &str) -> String {
    let mut out = String::from("\"");
    for c in s.chars() {
        match c {
            '"' | '\\' => {
                out.push('\\');
                out.push(c)
            }
            c if c.is_control() => out.push_str(&format!("\\u{:04x}", c as u32)),
            _ => out.push(c),
        }
    }
    out.push('"');
    out
}
type Fields = BTreeMap<String, String>;
fn string(s: &mut &str) -> Option<String> {
    *s = s.strip_prefix('"')?;
    let mut out = String::new();
    while let Some(c) = s.chars().next() {
        *s = &s[c.len_utf8()..];
        match c {
            '"' => return Some(out),
            '\\' => {
                let e = s.chars().next()?;
                *s = &s[e.len_utf8()..];
                out.push(match e {
                    'n' => '\n',
                    't' => '\t',
                    'r' => '\r',
                    'b' => '\x08',
                    'f' => '\x0c',
                    '"' | '/' | '\\' => e,
                    'u' => {
                        fn unit(s: &mut &str) -> Option<u16> {
                            let digits = s.get(..4)?;
                            if !digits.bytes().all(|b| b.is_ascii_hexdigit()) {
                                return None;
                            }
                            *s = &s[4..];
                            u16::from_str_radix(digits, 16).ok()
                        }
                        let first = unit(s)?;
                        if (0xd800..=0xdbff).contains(&first) {
                            *s = s.strip_prefix(r"\u")?;
                            char::decode_utf16([first, unit(s)?]).next()?.ok()?
                        } else {
                            char::from_u32(u32::from(first))?
                        }
                    }
                    _ => return None,
                })
            }
            c if c < ' ' => return None,
            _ => out.push(c),
        }
    }
    None
}
fn value(s: &mut &str, key: &str, m: &mut Fields, depth: u8) -> Option<()> {
    if depth > 32 {
        return None;
    }
    *s = s.trim_start();
    let object = s.starts_with('{');
    if object || s.starts_with('[') {
        let close = if object { '}' } else { ']' };
        *s = s[1..].trim_start();
        if !s.starts_with(close) {
            loop {
                let child = if object {
                    let name = string(s)?;
                    *s = s.trim_start().strip_prefix(':')?;
                    format!("{key}.{name}")
                } else {
                    key.to_owned()
                };
                value(s, &child, m, depth + 1)?;
                *s = s.trim_start();
                if s.starts_with(close) {
                    break;
                }
                *s = s.strip_prefix(',')?.trim_start();
            }
        }
        *s = s.strip_prefix(close)?;
    } else {
        let v = if s.starts_with('"') {
            string(s)?
        } else {
            let n = s.find([',', ']', '}']).unwrap_or(s.len());
            let v = s[..n].trim();
            if !matches!(v, "true" | "false" | "null") && v.parse::<f64>().is_err() {
                return None;
            }
            *s = &s[n..];
            if v == "null" {
                return Some(());
            }
            v.to_owned()
        };
        m.entry(key.to_owned()).or_insert(v);
    }
    Some(())
}
fn is_trusted_store_binary(path: &str) -> bool {
    (path.starts_with("/nix/store/") || path.starts_with("/run/current-system/"))
        && !path.split('/').any(|s| s == "..")
}

fn external(ip: &str) -> bool {
    match ip.parse::<std::net::IpAddr>() {
        Ok(std::net::IpAddr::V4(v)) => !v.is_loopback() && !v.is_unspecified(),
        Ok(std::net::IpAddr::V6(v)) => {
            !v.is_loopback()
                && !v.is_unspecified()
                && !v
                    .to_ipv4_mapped()
                    .is_some_and(|a| a.is_loopback() || a.is_unspecified())
        }
        Err(_) => {
            !ip.eq_ignore_ascii_case("localhost")
                && ip.bytes().any(|b| b.is_ascii_alphabetic())
                && ip.split('.').all(|label| {
                    !label.is_empty()
                        && !label.starts_with('-')
                        && !label.ends_with('-')
                        && label
                            .bytes()
                            .all(|b| b.is_ascii_alphanumeric() || b == b'-')
                })
        }
    }
}
#[must_use]
pub fn parse(line: &str, tetragon: bool) -> Option<Flow> {
    let mut m = Fields::new();
    let mut s = line.trim();
    if s.len() > 1048576 || !s.starts_with('{') {
        return None;
    }
    value(&mut s, "", &mut m, 0)?;
    if !s.trim().is_empty() {
        return None;
    }
    let get = |keys: &[&str]| {
        keys.iter()
            .find_map(|k| m.get(*k))
            .cloned()
            .unwrap_or_default()
    };
    let prefix = if m.keys().any(|k| k.starts_with(".process_kprobe.")) {
        ".process_kprobe"
    } else {
        ".process_exec"
    };
    let field = |k: &str| {
        get(&[
            &format!("{prefix}.process.{k}"),
            &format!("{prefix}.{k}"),
            &format!(".{k}"),
            &format!(".process.{k}"),
        ])
    };
    let mut f = Flow {
        binary: field("binary"),
        pid: field("pid").parse().unwrap_or_default(),
        uid: field("uid").parse().unwrap_or_default(),
        timestamp: get(&[".time", ".timestamp"]),
        dst_ip: field("dst_ip"),
        dst_host: field("dst_host"),
        dst_port: field("dst_port").parse().unwrap_or_default(),
        bytes_out: field("bytes_out").parse().unwrap_or_default(),
        action: field("action"),
        path: if tetragon {
            field("path")
        } else {
            String::new()
        },
        ..Default::default()
    };
    if tetragon {
        if prefix == ".process_kprobe" {
            f.action = field("function_name");
            match f.action.as_str() {
                "tcp_connect" | "udp_sendmsg" => {
                    if f.dst_ip.is_empty() {
                        f.dst_ip = get(&[
                            ".process_kprobe.args.sock_arg.daddr",
                            ".process_kprobe.args.sock_arg.dst_ip",
                        ])
                    }
                    if f.dst_port == 0 {
                        f.dst_port = get(&[".process_kprobe.args.sock_arg.dport"])
                            .parse()
                            .unwrap_or_default()
                    }
                }
                "security_file_open" => {
                    if f.path.is_empty() {
                        f.path = get(&[".process_kprobe.args.file_arg.path"])
                    }
                    f.dst_ip.clear();
                    f.dst_host.clear()
                }
                _ => return None,
            }
        } else {
            f.action = "process_exec".into()
        }
    } else {
        f.binary = get(&[".process", ".process.path", ".binary"])
    }
    if f.binary.is_empty() {
        return None;
    }
    f.is_external = if f.dst_ip.is_empty() {
        external(&f.dst_host)
    } else {
        external(&f.dst_ip)
    };
    Some(f)
}
#[must_use]
pub fn socket(line: &str) -> Option<Flow> {
    let mut cols = line.split_whitespace();
    let (ip, port) = cols.nth(2)?.split_once(':')?;
    if ip.len() != 8 || port.len() != 4 {
        return None;
    }
    let dst_ip = Ipv4Addr::from(u32::from_str_radix(ip, 16).ok()?.to_le_bytes()).to_string();
    let state = match cols.next()? {
        "01" => "ESTABLISHED",
        "02" => "SYN_SENT",
        "03" => "SYN_RECV",
        "04" => "FIN_WAIT1",
        "05" => "FIN_WAIT2",
        "06" => "TIME_WAIT",
        "07" => "CLOSE",
        "08" => "CLOSE_WAIT",
        "09" => "LAST_ACK",
        "0A" => "LISTEN",
        "0B" => "CLOSING",
        "0C" => "NEW_SYN_RECV",
        _ => return None,
    };
    Some(Flow {
        is_external: external(&dst_ip),
        dst_ip,
        dst_port: u16::from_str_radix(port, 16).ok()?,
        state: state.into(),
        uid: cols.nth(3)?.parse().ok()?,
        ..Default::default()
    })
}
#[derive(Debug, PartialEq)]
pub enum Rule {
    NonStoreExecEgress,
    UnusualProcAccess,
    FirstSeenDestination,
    HighEgressSpike,
}
pub struct Finding {
    pub rule: Rule,
    pub binary: String,
    pub destination: String,
}
#[derive(Default)]
pub struct Entry {
    pub destinations: BTreeSet<String>,
    pub count: usize,
    pub bytes: u128,
}
#[must_use]
pub fn audit(
    flows: &[Flow],
    baseline: Option<&BTreeSet<String>>,
    limit: u64,
) -> (Vec<Finding>, BTreeMap<String, Entry>) {
    let mut findings = Vec::new();
    let mut bom = BTreeMap::<String, Entry>::new();
    for f in flows {
        let dst = if f.dst_ip.is_empty() {
            &f.dst_host
        } else {
            &f.dst_ip
        };
        let mut emit = |rule| {
            findings.push(Finding {
                binary: f.binary.clone(),
                destination: if rule == Rule::UnusualProcAccess {
                    f.path.clone()
                } else {
                    dst.clone()
                },
                rule,
            })
        };
        let name = Path::new(&f.binary)
            .file_name()
            .and_then(|x| x.to_str())
            .unwrap_or_default();
        let mut segments = Vec::new();
        if f.path.starts_with('/') {
            for part in f.path.split('/') {
                match part {
                    "" | "." => (),
                    ".." => {
                        segments.pop();
                    }
                    _ => segments.push(part),
                }
            }
        }
        if let ["proc", pid, "cmdline" | "comm"] = segments.as_slice() {
            if !pid.is_empty()
                && pid.bytes().all(|x| x.is_ascii_digit())
                && (!is_trusted_store_binary(&f.binary)
                    || !matches!(
                        name,
                        "ps" | "top"
                            | "htop"
                            | "btop"
                            | "systemd"
                            | "tetragon"
                            | "opensnitchd"
                            | "ouros-netwatch"
                    ))
            {
                emit(Rule::UnusualProcAccess)
            }
        }
        if !f.is_external
            || f.binary.is_empty()
            || matches!(
                f.action.to_ascii_lowercase().as_str(),
                "deny" | "block" | "reject"
            )
        {
            continue;
        }
        if !is_trusted_store_binary(&f.binary) {
            emit(Rule::NonStoreExecEgress)
        }
        if baseline.is_some_and(|b| !b.contains(dst) && !b.contains(&f.dst_host)) {
            emit(Rule::FirstSeenDestination)
        }
        let entry = bom.entry(f.binary.clone()).or_default();
        entry.count += 1;
        entry.bytes += u128::from(f.bytes_out);
        entry.destinations.insert(dst.clone());
    }
    for (binary, e) in &bom {
        if e.bytes > u128::from(limit) {
            findings.push(Finding {
                rule: Rule::HighEgressSpike,
                binary: binary.clone(),
                destination: String::new(),
            })
        }
    }
    (findings, bom)
}
/// # Errors
/// Returns file errors and rejects records larger than one MiB.
pub fn read(path: &Path, optional: bool, mut consume: impl FnMut(&str)) -> std::io::Result<bool> {
    use std::io::{BufRead, BufReader, ErrorKind, Read};
    let file = match std::fs::File::open(path) {
        Err(e)
            if optional
                && matches!(e.kind(), ErrorKind::NotFound | ErrorKind::PermissionDenied) =>
        {
            return Ok(false)
        }
        result => result?,
    };
    let mut reader = BufReader::new(file);
    let mut line = String::new();
    loop {
        line.clear();
        let size = reader.by_ref().take(1048577).read_line(&mut line)?;
        if size == 0 {
            return Ok(true);
        }
        if size > 1048576 {
            return Err(std::io::Error::new(
                ErrorKind::InvalidData,
                "record exceeds 1 MiB",
            ));
        }
        consume(line.trim_end_matches(['\r', '\n']));
    }
}
#[test]
fn missing() {
    let path = Path::new("missing-netwatch-log");
    assert!(!read(path, true, |_| {}).unwrap());
    assert!(read(path, false, |_| {}).is_err());
}
#[test]
fn hardened() {
    let f = parse(
        r#"{"process_exec":{"process":{"binary":"/tmp/ps","arguments":"process_kprobe"}}}"#,
        true,
    )
    .unwrap();
    assert_eq!(f.binary, "/tmp/ps");
    let mut f=parse(r#"{"process":{"path":"/tmp/ps","pid":12,"uid":42},"dst_host":null,"dst_ip":"::ffff:127.0.0.1"}"#,false).unwrap();
    assert_eq!((f.pid, f.uid), (12, 42));
    assert!(f.dst_host.is_empty() && !f.is_external);
    f.path = "/proc//12/./cmdline".into();
    assert_eq!(audit(&[f], None, 0).0[0].destination, "/proc//12/./cmdline");
    assert_eq!(string(&mut r#""\uD83D\uDE00""#).unwrap(), "😀");
    assert!(string(&mut r#""\u+123""#).is_none());
}
#[test]
fn sockets() {
    let f = socket("0: 00000000:0000 08080808:01BB 01 0 0 0 42").unwrap();
    assert_eq!((f.dst_ip.as_str(), f.dst_port), ("8.8.8.8", 443));
    assert!(!socket("0: x 0200007F:0001 07 0 0 0 0").unwrap().is_external);
    assert!(socket("bad").is_none())
}
#[test]
fn rules() {
    let f = parse(
        r#"{"process":"/tmp/a","dst_ip":"8.8.8.8","bytes_out":7}"#,
        false,
    )
    .unwrap();
    let g=parse(r#"{"process_kprobe":{"process":{"binary":"/tmp/a"},"function_name":"security_file_open","args":[{"file_arg":{"path":"/proc/12/comm"}}]}}"#,true).unwrap();
    let (a, b) = audit(
        &[
            g,
            parse(r#"{"process":"/tmp/a","dst_ip":"8.8.8.8"}"#, false).unwrap(),
            f,
        ],
        Some(&BTreeSet::new()),
        6,
    );
    for rule in [
        Rule::HighEgressSpike,
        Rule::FirstSeenDestination,
        Rule::NonStoreExecEgress,
        Rule::UnusualProcAccess,
    ] {
        assert!(a.iter().any(|x| x.rule == rule))
    }
    assert_eq!(b["/tmp/a"].destinations.len(), 1)
}

#[test]
fn review_cases() {
    for host in ["127.0.0.1", "LOCALHOST"] {
        let flow = parse(
            &format!(r#"{{"process":"/tmp/a","dst_host":"{host}"}}"#),
            false,
        )
        .unwrap();
        assert!(!flow.is_external);
    }
    let mut flow = parse(
        r#"{"process":{"path":"/nix/store/../../../tmp/malware"},"dst_ip":"192.0.2.1"}"#,
        false,
    )
    .unwrap();
    assert_eq!(flow.path, "");
    assert_eq!(flow.binary, "/nix/store/../../../tmp/malware");
    assert!(audit(std::slice::from_ref(&flow), None, 6)
        .0
        .iter()
        .any(|x| x.rule == Rule::NonStoreExecEgress));
    flow.action = "DENY".into();
    assert!(audit(std::slice::from_ref(&flow), None, 6).1.is_empty());
    for path in ["/proc/12/task/../cmdline", "/tmp/../proc/12/cmdline"] {
        flow.path = path.into();
        assert!(audit(std::slice::from_ref(&flow), None, 6)
            .0
            .iter()
            .any(|x| x.rule == Rule::UnusualProcAccess));
    }
}
