use std::process::{Command, ExitCode};

fn run(program: &str, args: &[&str]) -> bool {
    match Command::new(program).args(args).status() {
        Ok(status) => status.success(),
        Err(error) => {
            eprintln!("failed to start {program}: {error}");
            false
        }
    }
}

fn main() -> ExitCode {
    let mut args = std::env::args().skip(1);
    if args.next().as_deref() != Some("check") || args.next().is_some() {
        eprintln!("usage: cargo xtask check");
        return ExitCode::FAILURE;
    }
    let commands: &[(&str, &[&str])] = &[
        ("python3", &["-I", "tools/check_repository.py"]),
        (
            "python3",
            &["-I", "-m", "unittest", "discover", "-s", "tests/tooling"],
        ),
        ("cargo", &["fmt", "--all", "--", "--check"]),
        (
            "cargo",
            &[
                "clippy",
                "--locked",
                "--workspace",
                "--all-targets",
                "--",
                "-D",
                "warnings",
            ],
        ),
        ("cargo", &["test", "--locked", "--workspace"]),
    ];
    for (program, args) in commands {
        if !run(program, args) {
            return ExitCode::FAILURE;
        }
    }
    ExitCode::SUCCESS
}
