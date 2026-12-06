# Decisions & deviations

Format: decision — why.

- **AGP 8.13.2 / Kotlin 2.2.21 / Compose BOM 2025.09.00 / Ktor 3.2.3** — newest AGP 9 needs Gradle 9; spec fixes Gradle 8.14.3 and compileSdk 35, so we pin the newest toolchain combination that supports both. Newer Compose BOMs require compileSdk 36.
- **Icons are in-code vector paths (`HandsIcons`)** — avoids `material-icons-extended` (large) and keeps the app lean.
- **Fonts**: IBM Plex Sans Arabic 400/500/600/700 bundled in `res/font` (OFL license copy in `docs/FONT-OFL.txt`).
