use std::{collections::BTreeSet, path::Path, process::Command};

fn run(dir: &Path, args: &[&str]) -> String {
    let result = Command::new(env!("CARGO_BIN_EXE_ouros-tickets"))
        .current_dir(dir)
        .args(args)
        .output()
        .unwrap();
    assert!(
        result.status.success(),
        "{args:?}: {}",
        String::from_utf8_lossy(&result.stderr)
    );
    String::from_utf8(result.stdout).unwrap()
}

fn random(seed: &mut u64) -> usize {
    *seed = seed.wrapping_mul(6364136223846793005).wrapping_add(1);
    (*seed >> 32) as usize
}

#[test]
fn randomized_dags() {
    let mut seed = 42;
    let root = std::env::temp_dir().join(format!(
        "fa1-{}-{}",
        std::process::id(),
        std::time::SystemTime::now()
            .duration_since(std::time::UNIX_EPOCH)
            .unwrap()
            .as_nanos()
    ));
    for case in 0..200 {
        let dir = root.join(case.to_string());
        std::fs::create_dir_all(&dir).unwrap();
        let ids: Vec<_> = (0..8).map(|i| format!("T{i}")).collect();
        let mut edges = [
            vec![1, 2],
            vec![],
            vec![],
            vec![],
            vec![],
            vec![],
            vec![],
            vec![],
        ];
        let mut paths = Vec::new();
        for i in 0..ids.len() {
            // Forward edges give a topological order by construction.
            if i >= 2 {
                for j in i + 1..ids.len() {
                    if random(&mut seed).is_multiple_of(3) {
                        edges[i].push(j);
                    }
                }
            }
            let path = match i {
                0 => "closed".to_string(),
                1 => "./shared".to_string(),
                2 => "shared".to_string(),
                _ => format!("p{}", random(&mut seed) % 3),
            };
            let mut args = vec![
                "add",
                &ids[i],
                "title",
                "--lane",
                "vm-verifiable",
                "--owned-paths",
                &path,
            ];
            for &j in &edges[i] {
                args.extend(["--blocks", &ids[j]]);
            }
            run(&dir, &args);
            paths.push(path);
        }
        let cycle = Command::new(env!("CARGO_BIN_EXE_ouros-tickets"))
            .current_dir(&dir)
            .args([
                "add",
                "T8",
                "title",
                "--lane",
                "vm-verifiable",
                "--blocks",
                "T8",
            ])
            .output()
            .unwrap();
        assert!(!cycle.status.success());
        assert!(String::from_utf8_lossy(&cycle.stderr).contains("blocking cycle"));
        let before = run(&dir, &["ready", "--disjoint"]);
        assert!(before.lines().any(|row| row.starts_with("T0\t")));
        for row in before.lines() {
            let id = row.split_whitespace().next().unwrap();
            let i = ids.iter().position(|s| s == id).unwrap();
            assert!(!edges.iter().any(|targets| targets.contains(&i)));
        }
        run(&dir, &["claim", "T0"]);
        run(&dir, &["close", "T0"]);
        let records = std::fs::read_to_string(dir.join(".agent/tickets/tickets.jsonl")).unwrap();
        let listed = run(&dir, &["list", "--json"]);
        assert_eq!(records.lines().count(), ids.len());
        assert_eq!(listed.matches("\"id\":").count(), ids.len());
        for id in &ids {
            let key = format!("\"id\":\"{id}\"");
            assert_eq!(records.matches(&key).count(), 1);
            assert_eq!(listed.matches(&key).count(), 1);
        }
        let ready = run(&dir, &["ready", "--disjoint"]);
        let mut owned = BTreeSet::new();
        for row in ready.lines() {
            let id = row.split_whitespace().next().unwrap();
            let i = ids.iter().position(|s| s == id).unwrap();
            assert_ne!(i, 0);
            assert!(!edges[1..].iter().any(|targets| targets.contains(&i)));
            assert!(owned.insert(paths[i].trim_start_matches("./")));
        }
        assert!(owned.contains("shared"));
    }
}
