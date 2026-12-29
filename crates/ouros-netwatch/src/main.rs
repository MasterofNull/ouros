use ouros_netwatch::{audit, parse, quote, read, socket, Rule};
use std::{collections::BTreeSet, path::Path};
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
            rows.push(format!(r#"{{"binary":{},"pid":{},"uid":{},"dst_ip":{},"dst_host":{},"dst_port":{},"action":{},"bytes_out":{},"path":{},"timestamp":{},"state":{},"is_external":{}}}"#,quote(&f.binary),f.pid,f.uid,quote(&f.dst_ip),quote(&f.dst_host),f.dst_port,quote(&f.action),f.bytes_out,quote(&f.path),quote(&f.timestamp),quote(&f.state),f.is_external));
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
