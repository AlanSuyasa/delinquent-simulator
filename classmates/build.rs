//! Builds ReLoq C (GPL-3.0, https://github.com/hozosch/Reloq-C) from its source, the way the
//! project's own `eci` build does: the openevv61 language rules as one library, then the ReLoq
//! core with its ECI interface. Their build uses MinGW; this uses Clang, because Microsoft's C
//! compiler has no C99 complex numbers. RELOQ_CC names another compiler.
//!
//! The source is looked for in RELOQ_SRC, then `third_party/reloq-c`. If neither is there, the
//! build downloads ReLoq C at the commit below from GitHub into `third_party/reloq-c`, with the
//! curl and tar that come with Windows. RELOQ_OFFLINE=1 stops it. Without the source the game
//! still builds, and the class says nothing.

use std::path::{Path, PathBuf};
use std::process::Command;

/// The ReLoq C commit the game is built and tested with.
const RELOQ_COMMIT: &str = "77eec00fb6de708a4f5a87135cf08d11d5585dc0";
const RELOQ_REPO: &str = "https://github.com/hozosch/Reloq-C";

/// Downloads ReLoq C's source into `dest`: only the parts the build uses, and its licence and notices.
fn download(dest: &Path) -> Result<(), String> {
    let parent = dest.parent().ok_or("no parent folder")?;
    std::fs::create_dir_all(parent).map_err(|e| e.to_string())?;
    let tmp = parent.join("reloq-c.download");
    let _ = std::fs::remove_dir_all(&tmp);
    std::fs::create_dir_all(&tmp).map_err(|e| e.to_string())?;
    let archive = tmp.join("reloq-c.tar.gz");
    let url = format!("{RELOQ_REPO}/archive/{RELOQ_COMMIT}.tar.gz");
    println!("cargo:warning=Downloading ReLoq C for the classmates' voices: {url}");
    let ok = Command::new("curl").args(["-sSfL", "--retry", "3", "-o"]).arg(&archive).arg(&url).status().map_err(|e| format!("curl: {e}"))?;
    if !ok.success() {
        return Err(format!("curl failed: {ok}"));
    }
    let top = format!("Reloq-C-{RELOQ_COMMIT}");
    let mut tar = Command::new("tar");
    tar.arg("-xzf").arg(&archive).arg("-C").arg(&tmp).arg("--strip-components=1");
    for part in ["src", "include", "eci", "vendor", "LICENSE", "NOTICE", "README.md"] {
        tar.arg(format!("{top}/{part}"));
    }
    let ok = tar.status().map_err(|e| format!("tar: {e}"))?;
    if !ok.success() {
        return Err(format!("tar failed: {ok}"));
    }
    std::fs::remove_file(&archive).map_err(|e| e.to_string())?;
    std::fs::write(tmp.join("COMMIT"), format!("{RELOQ_COMMIT}\n")).map_err(|e| e.to_string())?;
    if !tmp.join("src/reloq_eci.c").exists() {
        return Err("the download has no src/reloq_eci.c".into());
    }
    let _ = std::fs::remove_dir_all(dest);
    std::fs::rename(&tmp, dest).map_err(|e| e.to_string())
}

const LANGUAGES: [&str; 15] = ["enus61", "dede61", "ptbr", "fifi", "engb61", "eses61", "esmx61", "frfr61", "frca61", "itit61", "jajp61", "kokr61", "zhcn61", "zhtw61", "elgr61"];

fn c_files(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .map(|r| r.filter_map(|e| e.ok()).map(|e| e.path()).filter(|p| p.extension().is_some_and(|x| x == "c")).collect())
        .unwrap_or_default();
    v.sort();
    v
}

fn subdirs(dir: &Path) -> Vec<PathBuf> {
    let mut v: Vec<PathBuf> = std::fs::read_dir(dir)
        .map(|r| r.filter_map(|e| e.ok()).map(|e| e.path()).filter(|p| p.is_dir()).collect())
        .unwrap_or_default();
    v.sort();
    v
}

fn clang() -> Option<PathBuf> {
    println!("cargo:rerun-if-env-changed=RELOQ_CC");
    std::env::var("RELOQ_CC").ok().map(PathBuf::from).or_else(|| {
        [
            r"C:\Program Files (x86)\Microsoft Visual Studio\2022\BuildTools\VC\Tools\Llvm\x64\bin\clang.exe",
            r"C:\Program Files\Microsoft Visual Studio\2022\Community\VC\Tools\Llvm\x64\bin\clang.exe",
            r"C:\Program Files\LLVM\bin\clang.exe",
        ]
        .iter()
        .map(PathBuf::from)
        .find(|p| p.exists())
    })
}

fn base(cc: &Option<PathBuf>) -> cc::Build {
    let mut b = cc::Build::new();
    if let Some(c) = cc {
        b.compiler(c);
    }
    if cfg!(windows) {
        b.include(PathBuf::from(env!("CARGO_MANIFEST_DIR")).join("reloq_shim"));
        // MinGW's POSIX names for the C runtime's own.
        b.define("strncasecmp", "_strnicmp").define("strcasecmp", "_stricmp");
    }
    b.warnings(false).opt_level(2);
    b.flag_if_supported("-ffp-contract=off").flag_if_supported("-fno-strict-aliasing").flag_if_supported("-fcx-limited-range");
    b.flag_if_supported("-Wno-everything").flag_if_supported("-ffunction-sections").flag_if_supported("-fdata-sections");
    b
}

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=reloq_shim/complex.h");
    println!("cargo:rerun-if-env-changed=RELOQ_SRC");
    println!("cargo:rustc-check-cfg=cfg(reloq)");
    let here = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    let places = [here.join("../third_party/reloq-c")];
    for p in &places {
        println!("cargo:rerun-if-changed={}", p.join("src/reloq_eci.c").display());
    }
    println!("cargo:rerun-if-env-changed=RELOQ_OFFLINE");
    let mut root = std::env::var("RELOQ_SRC").ok().map(PathBuf::from).into_iter().chain(places.clone()).find(|p| p.join("src/reloq_eci.c").exists());
    if root.is_none() && std::env::var("RELOQ_OFFLINE").map_or(true, |v| v.is_empty() || v == "0") {
        match download(&places[0]) {
            Ok(()) => root = Some(places[0].clone()),
            Err(e) => println!("cargo:warning=Couldn't download ReLoq C ({e})."),
        }
    }
    let Some(root) = root else {
        println!("cargo:warning=No ReLoq C source, so the classmates are silent. Clone {RELOQ_REPO} to third_party/reloq-c, at {RELOQ_COMMIT}.");
        return;
    };
    println!("cargo:rustc-cfg=reloq");
    let cc = clang();
    let evv = root.join("vendor/openevv61");

    // The openevv61 language rules (vendor/openevv61/Makefile.native, parameters only).
    let mut dirs = vec![evv.join("rom/jajp"), evv.join("rom/cjk"), evv.join("rom/greek"), evv.join("src")];
    for d in subdirs(&evv.join("src")) {
        dirs.push(d.clone());
        dirs.extend(subdirs(&d));
    }
    let skip = [
        "port_posix.c",
        "klatt_rates.c",
        "klatt_state.c",
        "klatt_synth.c",
        "klatt_tables.c",
        "klatt_wide.c",
        "evv_klatttap.c",
        "eci_ssmlfilter.c",
        "eci_parserxml.c",
        "eci_xmltok.c",
        "eci_xmltok_tables.c",
    ];
    let mut rules = base(&cc);
    rules.std("gnu11").include(evv.join("include")).include(root.join("include"));
    for d in &dirs {
        rules.include(d);
    }
    for l in LANGUAGES {
        rules.include(evv.join("lang").join(l));
    }
    for (k, v) in [("EVV_ARENA", "1"), ("EVV_NO_BYTECODE", "1"), ("EVV_ROM_JAJP", "1"), ("RELOQ61_PARAMETERS_ONLY", "1")] {
        rules.define(k, v);
    }
    let mut n = 0;
    for d in &dirs {
        for f in c_files(d) {
            if !skip.iter().any(|s| f.file_name().is_some_and(|x| x == *s)) {
                rules.file(f);
                n += 1;
            }
        }
    }
    for l in LANGUAGES {
        for f in c_files(&evv.join("lang").join(l)) {
            rules.file(f);
            n += 1;
        }
    }
    for f in ["reloq_voice_filter.c", "reloq_orthography.c", "reloq_german_word_edges.c", "reloq_english_word_edges.c"] {
        rules.file(root.join("src").join(f));
    }
    assert!(n > 100, "only {n} openevv61 sources found");
    rules.compile("reloq61");

    // The ReLoq core and ECI interface (eci/Makefile's SOURCE).
    let mut core = base(&cc);
    core.std("c11").include(root.join("include")).include(root.join("src")).define("RELOQ_ECI_STATIC", None);
    for f in c_files(&root.join("src")) {
        let name = f.file_name().unwrap().to_string_lossy().to_string();
        let out = ["reloq_host.c", "reloq_voice_filter.c", "reloq_orthography.c", "reloq_german_word_edges.c"].contains(&name.as_str())
            || (name.starts_with("reloq_english") && name != "reloq_english_spr.c");
        if !out {
            core.file(f);
        }
    }
    if cfg!(windows) {
        core.file(root.join("eci/reloq_eci_fixed_math.c"));
    }
    core.compile("reloq");
    if cfg!(windows) {
        println!("cargo:rustc-link-lib=user32");
    }
}
