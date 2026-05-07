use tauri_plugin_sql::{Migration, MigrationKind};

#[cfg_attr(mobile, tauri::mobile_entry_point)]
pub fn run() {
    let migrations = vec![Migration {
        version: 1,
        description: "create analyses table",
        sql: "CREATE TABLE IF NOT EXISTS analyses (
            id                TEXT PRIMARY KEY,
            job_id            TEXT,
            video_filename    TEXT NOT NULL,
            procedure_type    TEXT NOT NULL,
            duration_seconds  REAL NOT NULL,
            analyzed_at       TEXT NOT NULL,
            video_path        TEXT,
            finding_count     INTEGER NOT NULL DEFAULT 0,
            safety_flag_count INTEGER NOT NULL DEFAULT 0,
            complete_result   TEXT NOT NULL
        )",
        kind: MigrationKind::Up,
    }];

    tauri::Builder::default()
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_fs::init())
        .plugin(
            tauri_plugin_sql::Builder::default()
                .add_migrations("sqlite:emma.db", migrations)
                .build(),
        )
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}
