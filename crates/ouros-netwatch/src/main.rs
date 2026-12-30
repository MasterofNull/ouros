use ouros_netwatch::{audit, parse, quote, read, socket, Rule};
use std::{collections::BTreeSet, path::Path};
macro_rules! flow_row {
    ($f:expr) => {{
        let f = &$f;
        format!(r#"{{"binary":{},"pid":{},"uid":{},"dst_ip":{},"dst_host":{},"dst_port":{},"action":{},"bytes_out":{},"path":{},"timestamp":{},"state":{},"is_external":{}}}"#,quote(&f.binary),f.pid,f.uid,quote(&f.dst_ip),quote(&f.dst_host),f.dst_port,quote(&f.action),f.bytes_out,quote(&f.path),quote(&f.timestamp),quote(&f.state),f.is_external)
    }};
}
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let mut args = std::env::args().skip(1);
    let mut tet = "/var/log/tetragon/tetragon.log".to_owned();
    let mut explicit = false;
    let mut open = None;
    let mut baseline = None;
    let mut limit = 10485760;
    let (mut json, mut only, mut ebom, mut live) = (false, false, false, false);
    while let Some(flag) = args.next() {
        let mut next = || args.next().ok_or("missing argument");
        match flag.as_str() {
            "-h" | "--help" => {
                println!("ouros-netwatch [--json] [--anomalies] [--ebom] [--tetragon-log PATH] [--opensnitch-log PATH] [--baseline PATH] [--spike-bytes N] [--live-proc]");
                return Ok(());
            }
            "--json" => json = true,
            "--anomalies" => only = true,
            "--ebom" => ebom = true,
            "--live-proc" => live = true,
            "--tetragon-log" => {
                explicit = true;
                tet = next()?
            }
            "--opensnitch-log" => open = Some(next()?),
            "--baseline" => {
                baseline = Some(
                    std::fs::read_to_string(next()?)?
                        .lines()
                        .map(str::trim)
                        .filter(|s| !s.is_empty())
                        .map(String::from)
                        .collect::<BTreeSet<_>>(),
                )
            }
            "--spike-bytes" => limit = next()?.parse()?,
            _ => return Err("unknown option".into()),
        }
    }
    let mut flows = Vec::new();
    let mut sources = Vec::new();
    for (name, path) in [
        ("tetragon", Some(tet)),
        ("opensnitch", open),
        ("tcp", live.then(|| "/proc/net/tcp".into())),
        ("udp", live.then(|| "/proc/net/udp".into())),
    ] {
        if let Some(path) = path {
            let path = Path::new(&path);
            if read(path, name == "tetragon" && !explicit, |l| {
                flows.extend(match name {
                    "tcp" | "udp" => socket(l),
                    _ => parse(l, name == "tetragon"),
                });
            })
            .map_err(|e| format!("{name} log {}: {e}", path.display()))?
            {
                sources.push(quote(name));
            }
        }
    }
    let (findings, bom) = audit(&flows, baseline.as_ref(), limit);
    let mut rows = Vec::new();
    let mut alerts = Vec::new();
    let mut entries = Vec::new();
    if !only && !ebom {
        for f in &flows {
            rows.push(flow_row!(f));
        }
    }
    for f in &findings {
        let (rule, severity) = match f.rule {
            Rule::NonStoreExecEgress => ("NON_STORE_EXEC_EGRESS", "HIGH"),
            Rule::UnusualProcAccess => ("UNUSUAL_PROC_ACCESS", "HIGH"),
            Rule::FirstSeenDestination => ("FIRST_SEEN_DESTINATION", "MEDIUM"),
            Rule::HighEgressSpike => ("HIGH_EGRESS_SPIKE", "MEDIUM"),
        };
        alerts.push(format!(
            r#"{{"rule":"{rule}","severity":"{severity}","binary":{},"destination":{}}}"#,
            quote(&f.binary),
            quote(&f.destination)
        ));
    }
    if ebom {
        for (binary, e) in bom {
            entries.push(format!(
                r#"{{"binary":{},"connections":{},"bytes_out":{},"destinations":[{}]}}"#,
                quote(&binary),
                e.count,
                e.bytes,
                e.destinations
                    .iter()
                    .map(|d| quote(d))
                    .collect::<Vec<_>>()
                    .join(",")
            ));
        }
    }
    if json {
        println!(
            r#"{{"schema_version":"ouros.netwatch.v1","telemetry_sources":[{}],"flows":[{}],"anomalies":[{}],"ebom":[{}],"summary":{{"flows":{},"anomalies":{}}}}}"#,
            sources.join(","),
            rows.join(","),
            alerts.join(","),
            entries.join(","),
            flows.len(),
            findings.len()
        )
    } else {
        for line in rows.iter().chain(&alerts).chain(&entries) {
            println!("{line}")
        }
    }
    Ok(())
}

#[cfg(test)]
mod invariants {
    use super::*;

    fn string(bytes: &mut std::iter::Peekable<std::str::Bytes<'_>>) {
        assert_eq!(bytes.next(), Some(b'"'));
        loop {
            match bytes.next().unwrap() {
                b'"' => return,
                b'\\' => match bytes.next().unwrap() {
                    b'u' => {
                        for _ in 0..4 {
                            assert!(bytes.next().unwrap().is_ascii_hexdigit());
                        }
                    }
                    escape => assert!(br#""\/bfnrt"#.contains(&escape)),
                },
                byte => assert!(byte >= 32),
            }
        }
    }

    fn validate_row(row: &str) {
        let mut bytes = row.bytes().peekable();
        assert_eq!(bytes.next(), Some(b'{'));
        for index in 0..12 {
            if index != 0 {
                assert_eq!(bytes.next(), Some(b','));
            }
            string(&mut bytes);
            assert_eq!(bytes.next(), Some(b':'));
            match bytes.peek().unwrap() {
                b'"' => string(&mut bytes),
                b't' | b'f' => {
                    let mut value = String::new();
                    while bytes.peek().is_some_and(u8::is_ascii_alphabetic) {
                        value.push(char::from(bytes.next().unwrap()));
                    }
                    assert!(matches!(value.as_str(), "true" | "false"));
                    assert_eq!(index, 11);
                }
                _ => {
                    let first = bytes.next().unwrap();
                    assert!(first.is_ascii_digit());
                    while bytes.peek().is_some_and(u8::is_ascii_digit) {
                        assert_ne!(first, b'0');
                        bytes.next();
                    }
                }
            }
        }
        assert_eq!(bytes.next(), Some(b'}'));
        assert!(bytes.next().is_none());
    }

    #[test]
    fn malformed_proc_net() {
        let valid =
            "0: 0100007F:1234 08080808:01BB 01 00000000:00000000 00:00000000 00000000 1000 0 42";
        let mut seed = 42u64;
        let mut random = || {
            seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1);
            (seed >> 32) as usize
        };
        let mut count = 0;
        for _ in 0..200 {
            let garbage: String = (0..random() % 256)
                .map(|_| (random() % 128) as u8 as char)
                .collect();
            for line in [
                valid.to_owned(),
                valid[..random() % valid.len()].to_owned(),
                valid.replace("08080808", "ZZZZZZZZ"),
                valid.replace("01BB", &"F".repeat(5 + random() % 128)),
                "0: 0100007F:1234".to_owned(),
                garbage.clone(),
                valid.replace("08080808", &garbage),
            ] {
                if let Some(flow) = socket(&line) {
                    validate_row(&flow_row!(flow));
                    count += 1;
                }
            }
        }
        assert!(count >= 200);
    }
}
