# android-apps: working notes

Read this first, whether you are Claude or a person picking the repo up on a new
machine. The repo is public: never commit hostnames, IP addresses, user names,
keys or passwords. Machine-specific settings go in `tools/local.env` (git-ignored).

## What this is

A monorepo of small Android apps that share one framework, in a single Gradle
build, with desktop versions (macOS, Windows, Linux) built from the same code:

| Path | What lives there |
|---|---|
| `build-logic/convention/` | Convention plugins `ehb54.android.application` and `ehb54.android.library` (SDK levels, Compose, versioning, signing, R8, lint), `ehb54.jvm.library` (plain Kotlin shared by an app's Android and desktop versions) and `ehb54.desktop.application` / `ehb54.desktop.library` (see Desktop apps). Shared build behavior changes here, never in an app's build file. |
| `core/ui/` | Shared Compose library: `AppTheme`, `BuildInfo`, `BuildInfoCard`, and the icons `core_ui_ic_add`, `core_ui_ic_more`, `core_ui_ic_back` (Google's material-icons library is deprecated, so icons are small vector drawables). Resources must start with `core_ui_` (`resourcePrefix`; lint warns otherwise). New shared code goes in `core/<module>/`; include it in `settings.gradle.kts`. |
| `apps/<name>/` | One app each, picked up automatically by `settings.gradle.kts`. Its build file sets `namespace` and `applicationId`, plus any dependencies only that app uses. `apps/starter` is the template for new apps. |
| `apps/quiz/` | Quiz, the flash-card app. Its rules come from a 1980/1993 terminal program: read `apps/quiz/DESIGN.md` before changing how sessions, levels or files work. |
| `shared/<name>/` | Plain Kotlin that apps/<name> and desktop/<name> both use (Quiz: rules, file formats, storage). No Android or desktop classes. |
| `desktop/<name>/` | The desktop version of apps/<name> (see Desktop apps). |
| `core/desktop/` | Framework for desktop apps, the counterpart of `core/ui`: theme, build info, Android resources and stand-ins for the Android classes apps use. |
| `gradle/libs.versions.toml` | Every version, including the SDK levels. |
| `lint.xml` | Lint settings shared by every module; each entry says why it is there. |
| `docker/Dockerfile`, `tools/` | The build pipeline (below). |
| `tools/wordlists/` | Noun frequency lists from public-domain texts (Gutenberg + spaCy + Wikidata + emoji), reviewed by hand, built into Quiz samples (online-only, in `apps/quiz/samples/`). Read its README before adding a list. |
| `tools/pictures/` | Original pictures for the word lists' picture cards, generated locally on Apple Silicon (MLX/mflux, ERNIE-Image-Turbo). The plan and the pick per word are committed, the images are not. Read its README and `PLAN.md`. |
| `tools/sounds/` | German speech for every text on the sample quizzes, generated locally on Apple Silicon (Qwen3-TTS, OmniVoice, Chatterbox, Piper), picked by Whisper and by ear; its `samples` step adds them to the sample zips (picture quizzes speak the word after the answer; listening and dictation quizzes). The picks are committed, the sounds are not. Read its README. |
| `tools/steiner/` | Questions on Rudolf Steiner's books and lectures (GA 1 to 23, 18a, 25 to 28, 93, 93a, 95 to 97, 99, 100, 102 to 106, 104a, 110, 112, 114, 116, 119 to 124, 126, 128 to 142, 144 to 149, 151, 153, 154, 157, 157a, 163, 166, 169, 170, 172, 175 to 177, 185 to 187, 195, 197, 199 to 201, 234, 312, 316), in our own words, built into online Quiz samples with one quiz per chapter or lecture; `topics/` gathers one topic a quiz from several volumes (Scythianus). Read its README before changing them or adding a volume. |
| `tools/bible/` | Questions on books of the King James Bible (the four Gospels and Revelation), one quiz per chapter, in the group Bible; built with `tools/steiner/quiz.py`. Read its README before changing them or adding a book. |
| `tools/rosicrucian/` | Questions on the three Rosicrucian texts (Fama Fraternitatis, Confessio Fraternitatis, the Chymical Wedding of Christian Rosenkreutz) in their public-domain English translations from Wikisource and archive.org, one quiz per part or day, in the group Rosicrucian; built with `tools/steiner/quiz.py`. Read its README before changing them. |
| `tools/blavatsky/` | Questions on the editor's own edition of Blavatsky's *Secret Doctrine* (1888, abridged and edited as suggested by Rudolf Steiner), one quiz per stanza or chapter, in the group Blavatsky; built with `tools/steiner/quiz.py`. The edition is not published, so its text stays out of the repo: `BLAVATSKY_EDITION` in `tools/local.env` names its folder. `key.py` does the same for her *Key to Theosophy* (1889, from Project Gutenberg). Read its README before changing them. |
| `tools/hall/` | Questions on four of Manly P. Hall's early books, public domain in the United States (*Initiates of the Flame* 1922, *Lost Keys of Freemasonry* 1923, *The Secret Teachings of All Ages* 1928, *Lectures on Ancient Philosophy* 1929), a quiz or more per chapter, built with `tools/steiner/quiz.py`, and nine quizzes that show the engravings and color plates of the *Secret Teachings* (`pictures.py`), in the group Manly P. Hall. Read its README before changing them. |
| `tools/schure/`, `besant/`, `kybalion/`, `heindel/`, `ouspensky/`, `russell/` | Questions on one book each, public domain in the United States: Édouard Schuré's *The Great Initiates*, Annie Besant's *Esoteric Christianity*, *The Kybalion* by "Three Initiates", Max Heindel's *The Rosicrucian Cosmo-Conception*, P. D. Ouspensky's *Tertium Organum* and Walter Russell's *The Universal One*, a quiz or more per chapter, each author a group (`authors` in `Groups.kt`); built with `tools/steiner/quiz.py`. Read the folder's README before changing them. |
| `tools/alchemy/` | Questions in English on eight alchemical texts in editions that are public domain in the United States (*The Hermetic Museum*, Geber, the *New Pearl of Great Price*, the *Turba*, *The Triumphal Chariot of Antimony*, Flamel, *Splendor Solis*, and Maier's *Atalanta Fugiens* from the Latin), a folder each, and three quizzes that show the emblems of *Atalanta Fugiens* and the paintings of *Splendor Solis*, in the group Alchemy; built with `tools/steiner/quiz.py`. Read its README and the folder's before changing them or adding a text. |
| `tools/zanoni/`, `tools/stgermain/` | Questions on Edward Bulwer-Lytton's Rosicrucian novel *Zanoni* (group Bulwer-Lytton), and on two books on the Comte de St. Germain (group St. Germain): Isabel Cooper-Oakley's life of him and *The Most Holy Trinosophia*, attributed to him, in Manly P. Hall's edition; built with `tools/steiner/quiz.py`. Read the folder's README before changing them. |
| `tools/medieval/` | Questions in English on medieval Latin texts read in the original: Alan of Lille's *Anticlaudianus* (about 1182), from IntraText's Latin edition, one quiz per book (the prologues with Book 1), in the group Medieval; built with `tools/steiner/quiz.py`. Read its README before changing them or adding a text. |
| `tools/grail/` | Questions on Parzival and the Grail: Wolfram's *Parzival* (Weston's translation), *The High History of the Holy Graal*, *Peredur*, Malory's quest of the Sangreal and Weston's *From Ritual to Romance*, all from Project Gutenberg, and topic quizzes on what Steiner says of the Grail in several volumes, a folder each, in the group Grail; built with `tools/steiner/quiz.py`. Read its README before changing them. |
| `tools/reading/` | German reading quizzes, all in German: questions on Grimm's, Andersen's and Bechstein's tales, Grimm's legends and Germanic myths from Gutenberg, one workbook per level (ranked by readability and rare words), one quiz per tale with the tale to read in the app, in the group German, Reading; with each level, German–English lists of its new nouns, verbs, adjectives and adverbs to learn first, the level's at once and each tale's before it (`vocab.py`); built with `tools/steiner/quiz.py`. Read its README before changing them or adding a tale. |
| `tools/verses/` | German → English quizzes of every word of Rudolf Steiner's *Anthroposophischer Seelenkalender* (52 weeks) and *Grundsteinspruch* (both versions), the verses carried as the text to read, eight quizzes from the commonest words to Steiner's own compounds, each German word spoken after the answer (`tools/sounds`), in the group German, Steiner verses (`verses.py`). Read its README before changing them. |
| `.github/workflows/build.yml` | CI and the GitHub Pages download site. |
| `keystore/debug.keystore` | Shared debug signing key (see Signing). |

Stack: Kotlin, Jetpack Compose with Material 3, AGP 9 with its built-in Kotlin
support (no `org.jetbrains.kotlin.android` plugin in modules; the root build file
only pins its version), Gradle with configuration cache and build cache, JDK 21 to
run the build, Java 17 bytecode. Desktop apps use JetBrains' Compose
Multiplatform (Compose for Desktop) on the JVM; Android apps keep Google's Compose.

## Device constraints

- `minSdk` is 26 (Android 8.0) and must stay at 28 or lower: the test phone, a
  Galaxy S8+, cannot go past Android 9 (API 28).
- Any API above 26 needs a `Build.VERSION.SDK_INT` check (lint's NewApi check
  fails the build otherwise). `AppTheme` shows the pattern for dynamic color.
- `compileSdk` only decides which APIs code may call; current Compose requires 37.

## Building

There is one recipe, `tools/ci-build.sh`: `lint unitTests assembleDebug
bundleRelease packageDistributionForCurrentOS` across all modules (`unitTests` is
each module's own: `testDebugUnitTest` on Android, `test` on the JVM; the last task
makes the desktop installers for the OS it runs on). Arguments replace the task
list, e.g. `tools/ci-build.sh :apps:starter:assembleDebug`; `tools/ci-build.sh
desktop` builds only the desktop apps (`-PdesktopOnly` leaves the Android modules
out of the build). Version numbers come from git via
`tools/version-env.sh`, so the same commit gets the same numbers everywhere:

- versionCode = number of commits on HEAD (only grows along `main`);
- versionName = `0.1.<versionCode>-<sha>`, with `-dirty` for uncommitted changes.

Ways to run it:

1. **GitHub Actions**: every push and pull request. The Linux job runs the whole
   recipe; macOS (Apple silicon on `macos-15`, Intel on `macos-15-intel`) and
   Windows jobs build the desktop installers; `tools/collect-dist.sh` gathers each
   job's results. A push to `main` also deploys the download site to
   `https://ehb54.github.io/android-apps/<app>/`.
2. **Any Docker host**: `tools/docker-build.sh [tasks]`. Builds the image from
   `docker/Dockerfile` (JDK 21, Gradle, SDK; tagged by compileSdk and build-tools,
   so a version bump builds a new one), runs the recipe in it as the calling user,
   and keeps the Gradle and Android caches in `../android-apps-state`.
3. **Laptop to a remote Docker host**: put `BUILD_HOST=<ssh alias>` in
   `tools/local.env`, then `tools/remote-build.sh [tasks]`. It rsyncs the checkout
   (including `.git`) to `~/claude/android-apps` on that host, runs
   `tools/docker-build.sh` there, and copies the debug APKs back to `out/`.
4. **Android Studio**: open the repository root; it is an ordinary Gradle project.

The SDK tools in the image are installed with `android --no-metrics sdk install`.
The `android` CLI that replaced `sdkmanager` reports usage to Google unless it gets
`--no-metrics`, and plain `sdkmanager` cannot turn that off.

### Gotchas

- **Renaming a resource folder** (e.g. `mipmap-anydpi-v26` to `mipmap-anydpi`) can
  make an incremental build lose the resource, and the Gradle build cache then
  stores the broken output, so even `clean` restores it ("resource mipmap/... not
  found"). Fix: delete `caches/build-cache-1` under the Gradle user home
  (`../android-apps-state/gradle/` for Docker builds) and build with `clean`.
- If AGP wants different build-tools, the Docker build fails because it cannot
  install into the image's SDK. Set `androidBuildTools` in the toml to the version
  it names.
- From API 37 the SDK platform packages carry a minor version (`android-37.0`);
  `tools/docker-build.sh` adds the `.0` itself.
- On an arm64 Docker host (Apple Silicon), the image's SDK tools are x86-64
  only and the arm64 image fails to install them ("rosetta error: failed to
  open elf at /lib64/ld-linux-x86-64.so.2"). Run
  `DOCKER_DEFAULT_PLATFORM=linux/amd64 tools/docker-build.sh` to build and run
  the amd64 image under Rosetta (slower; the Quiz unit tests take minutes).

## Tests

- Plain Kotlin logic (engines, file formats, storage) lives in `shared/<app>/`
  with JVM unit tests in its `src/test/`. Keep it free of Android classes so it
  stays testable and the desktop app can use it.
- Tests read English text. JVM tests run in English whatever the computer's
  language (`user.language` in build-logic's `Jvm.kt`); Robolectric's default
  is English too.
- UI tests run the real app on **Robolectric** (the Android framework on the JVM),
  with no device or emulator: see `apps/quiz/src/test/.../QuizUiTest.kt`. What it
  took to make them work:
  - **One test per class**, and `forkEvery = 1` on the test task. A second test
    in the same JVM sees the previous test's screen rather than its own.
  - `@GraphicsMode(LEGACY)`. Native graphics aborts the JVM
    (`JniConstants: Class not found: java/nio/ShortBuffer`) when pictures are
    decoded off the main thread.
  - JVM flags `--add-exports/--add-opens java.base/jdk.internal.access=ALL-UNNAMED`
    for Robolectric's Android 17 runtime on JDK 21.
  - Pinned `androidx.test` core and Espresso: the Compose test library still
    pulls Espresso 3.5, which calls an `InputManager` method that Android 17 removed.
  - `@Config(qualifiers = "w412dp-h846dp-xxhdpi")` (the S8+ screen). Robolectric's
    default 320×470 px screen leaves buttons off-screen, and taps on them do nothing.
  - On a timeout, the `waitForText` helper prints the whole semantics tree; read
    it before guessing.
  - Lists scroll under the top bar, and `performScrollToNode` counts that area as
    visible, so a tap on a button there hits the bar. `pressInList` presses list
    buttons through their click action instead.
- Sample files: `src/main/assets/samples/` (built into the app) and
  `apps/<app>/samples/` (online only). `tools/make-site.sh` publishes both, with
  `apps/<app>/samples/catalog.json`, to `<app>/samples/` on the download site.
  Quiz's Sample quizzes screen lists the catalog there and downloads what the
  user adds (see `apps/quiz/DESIGN.md`; the catalog is regenerated by a test).

## Desktop apps

`desktop/<name>/` is the desktop version of `apps/<name>`, built from the Android
app's own code, so the Android app is never edited for it and screens exist once:

- **Sources.** The Android app's Kotlin (screens, view model) is compiled for the
  desktop by `copyAndroidSources` (build-logic's `CopyAndroidSources`), which points
  its Android imports (`android.*`, `androidx.activity`, `androidx.lifecycle`,
  `androidx.compose.ui.res`, `LocalContext`, `core.ui`) at stand-ins of the same
  names in `core/desktop` (`AndroidCompat.kt`, `Resources.kt`, `Back.kt`). A file
  in `desktop/<name>/src/main/kotlin` replaces the Android file at the same path
  (Quiz: `data/Images.kt`, pictures with Skia; `ui/SoundPlayer.kt`, sound with
  Java Sound; `ui/Away.kt`, the window losing focus); `*Activity.kt` is left out, and the desktop app has its own `Main.kt`.
- **Resources.** `generateAndroidResources` turns the Android app's res folder
  (strings, plurals, colors, vector drawables) and assets into an `R` with Android
  style ids in the app's package, so `R.string.x` code compiles unchanged.
  `desktop/<name>/src/main/res` overrides entries by name (desktop wording, e.g.
  "Click" for "Tap"). Text is formatted with `String.format`, as on Android.
- **Missing stand-in.** A desktop build that fails with an unresolved
  `io.github.ehb54.core.desktop.<Name>` means the Android code started using an
  Android class with no stand-in: add one to `core/desktop` with the same
  signature (only what is used), or give the desktop app its own version of that file.
- **Behavior.** Escape is Back (`BackHandler`); file pickers are the system's
  Open and Save dialogs; data goes in the OS's application data folder
  (`AppFolders`: macOS `~/Library/Application Support/<App>`, Windows
  `%APPDATA%\<App>`, Linux `~/.local/share/<app>`).
- **Versions.** `BuildConfig` has the Android build's numbers. Installers need
  `MAJOR.MINOR.PATCH` (macOS wants MAJOR above 0, Windows MINOR at most 255), so
  their version is `1.0.<versionCode>`.
- **Installers.** `packageDistributionForCurrentOS`: `.dmg` on macOS, `.msi` on
  Windows, `.deb` on Linux, each with its own Java runtime, for the processor of
  the machine that builds it (hence two macOS jobs in CI). They are not signed:
  macOS asks for Control-click, Open the first time; Windows SmartScreen asks for
  More info, Run anyway. Signing (Apple Developer ID and notarization, a Windows
  code-signing certificate) is eb's decision. Each app's build file sets a fixed
  Windows `upgradeUuid`; never change it.
- **Icons.** The window and installer icons are the Android launcher icon
  (`ic_launcher_foreground` over the `ic_launcher_background` color), shown as
  Android launchers show it: the middle 72 of 108 dp on a rounded square.
  `generateInstallerIcons` runs core/desktop's `InstallerIcons.kt` to draw
  `.icns` (macOS, inside Apple's 824-of-1024 grid), `.ico` (Windows, 16 to 256 px)
  and `.png` (Linux) into `build/generated/installerIcons`; nothing is drawn by hand.
- **Running one from a checkout:** `./gradlew :desktop:quiz:run` on a computer
  with a screen (not on the build hosts).
- **Tests:** `src/test/` with Compose's desktop test rule (`createComposeRule`),
  which renders off screen, so they run headless in CI and Docker.

## iPhone (not started)

eb asked in 2026-11 what an iPhone version of Quiz would take, and set it aside.
What we found, for whoever picks it up:

- **Screens carry over.** Compose Multiplatform also targets iOS, so the Android
  screens could be compiled for the iPhone the way the desktop does it
  (`copyAndroidSources` with stand-ins). Pictures can keep Skia, which runs on iOS.
- **Shared code first.** iOS runs Kotlin/Native, which has no Java library, so
  `shared/quiz` would become a Kotlin Multiplatform module with cross-platform
  replacements for its Java calls: files (`java.io`, `java.nio.file` in
  `QuizStore.kt`), zip (`QuizFiles.kt`), xlsx XML (`Spreadsheet.kt`), sample
  downloads (`HttpURLConnection` in `SampleLibrary.kt`), umlaut normalization
  (`Normalizer` in `Answers.kt`), sample fingerprints (`MessageDigest`) and
  `String.format` (both in `Samples.kt`), and UUIDs. The Android app's own code
  uses `java.io.File`, `UUID` and `Executors`, which would need stand-ins. This
  step changes the Android and desktop builds too, so both get re-tested; it is
  the riskiest part.
- **`core/ios`**, the counterpart of `core/desktop`: the Android stand-ins,
  resources (text formatting without `String.format`), sound through AVFoundation,
  Open and Save through the document picker, "away" as the app going to the
  background, and the app's data folder.
- **Build.** A small Xcode project wrapping the Compose view, built on a Mac with
  Xcode. GitHub's macOS runners have it, and the iOS Simulator can run tests there.
- **Installing.** An iPhone installs only apps Apple has signed for it, so the
  download page cannot serve one. Either a free Apple ID (Xcode on a Mac installs
  the app over a cable onto one's own phone; it stops opening after 7 days and
  has to be reinstalled; the Mac needs an Xcode recent enough for the phone's iOS),
  or the Apple Developer Program ($99 a year: CI signs the app and uploads it to
  TestFlight, where testers install it and each build lasts 90 days; the App
  Store follows from there). Certificates and keys would be CI secrets, never in
  the repo. The route is eb's decision, like the other signing.
- **Web instead.** A Compose for Web (Wasm) build, after the same shared-code
  step, would reach iPhones through Safari from the download site with no Apple
  account. But Safari may clear a site's stored data after about a week unused,
  unless the page is added to the home screen, so progress could be lost.

## Getting an app onto the phone

**Download page.** On the phone, open `https://ehb54.github.io/android-apps/` and
tap the app, then Download APK. Open the downloaded file; the first time, Android
asks to allow the browser to install unknown apps (Settings, then allow from this
source). Play Protect may warn about an unknown developer: choose Install anyway.
Pages can cache for about 10 minutes after a deploy; the APK file name carries the
versionCode, so the page never points at a mismatched file.

**USB (adb).**
1. Once, on the phone: Settings > About phone > Software information, tap Build
   number seven times. Then Settings > Developer options > USB debugging on.
2. Connect with a data cable (many cables are charge-only). Unlock the phone and
   accept "Allow USB debugging?" (tick Always allow from this computer).
3. `adb devices` must list the phone as `device`. `unauthorized` means the prompt
   was not accepted; no line at all usually means the cable, or the phone's USB mode
   (pull down the notification shade and pick File transfer). On a Mac, quit
   Samsung Smart Switch or Android File Transfer if they are running, since they
   can hold the device.
4. `tools/adb-install.sh [app]` installs `out/<app>-debug.apk` over the previous
   version and keeps its data. Set `ADB=` in `tools/local.env` if adb is not on PATH.

**adb over Wi-Fi.** Android 9 has no Wireless debugging setting. While connected
by USB, run `adb tcpip 5555`, unplug, and `adb connect <phone-ip>:5555`. This lasts
until the phone reboots.

## Signing

- **Debug:** `keystore/debug.keystore` is committed and public on purpose (the
  standard passwords `android` / alias `androiddebugkey`). Every host and CI run
  signs with it, so debug builds install over each other. Never sign anything
  else with it.
- **Release (Google Play upload key):** never in the repo. Make it once, keep it and
  its password outside the repo, and back it up:
  `keytool -genkeypair -keystore upload.jks -alias upload -keyalg RSA -keysize 4096 -validity 10000`
  Then set the Gradle properties `uploadStoreFile`, `uploadStorePassword`,
  `uploadKeyAlias` and `uploadKeyPassword`, either in `~/.gradle/gradle.properties`
  (under `GRADLE_USER_HOME`; for Docker builds that is
  `../android-apps-state/gradle/gradle.properties`) or, in CI, as secrets passed as
  `ORG_GRADLE_PROJECT_<name>` environment variables. Without them `bundleRelease`
  still runs R8 and produces an unsigned bundle, which is how CI checks release builds.
- Enroll each app in Play App Signing. Google then holds the real signing key, and
  a lost upload key can be reset from the Play Console.

## Getting a desktop app onto a computer

On the computer, open `https://ehb54.github.io/android-apps/<app>/` and pick the
installer for it under Desktop (macOS Apple silicon or Intel, Windows, Linux); the
page says how to get past the unsigned-app warnings.

## Adding an app

`tools/new-app.sh <name> "<App label>"` copies `apps/starter` to `apps/<name>`,
renames the package and sets the applicationId to `io.github.ehb54.<name>` (it is
permanent once the app is on Play, so pick the name carefully). Then change its
icon colors in `res/values/colors.xml` and `res/drawable/ic_launcher_foreground.xml`
(its desktop version, if it gets one, draws its icons from the same two),
build, and commit. CI builds it and the download site lists it automatically.

## Play-readiness rules

Keep these so publishing an app is a Console task, not a code rewrite:

- `targetSdk` at the latest API level. Play raises its minimum every August; bump
  it in the toml and check that year's behavior changes.
- Release builds keep R8 and resource shrinking on. Code reached by reflection needs
  keep rules in `apps/<name>/proguard-rules.pro`.
- Upload `.aab` files (`bundleRelease`), not APKs.
- All UI text in string resources (plurals for counts), translated (see Languages).
- Edge-to-edge: `enableEdgeToEdge()` plus Scaffold insets (enforced on Android 15+).
- Backups: each app's `res/xml/data_extraction_rules.xml` (Android 12+) and
  `res/xml/backup_rules.xml` (older) must exclude anything that must not leave the
  device.
- Lint has to pass with no findings. Fix new warnings rather than adding a baseline;
  the few deliberate exceptions live in `lint.xml` with their reasons.
- Ask only for the permissions an app needs; each one becomes a Data safety answer
  in the Play Console, and every app needs a privacy policy URL there. Data an
  app sends is a Data safety answer too (Quiz's issue reports, see its DESIGN.md). Pick files
  and photos through the system pickers (`OpenDocument`, `CreateDocument`,
  `PickVisualMedia`), which need no storage permission.
- No native code at present. Adding any brings Play's 16 KB page-size requirement.
- Testing-only shortcuts are tied to `BuildConfig.DEBUG` so release builds never
  have them (Quiz: `ESCAPE_HATCH`, long-press the round counter to leave a session).

## Updating versions

- Edit `gradle/libs.versions.toml`. `kotlin` must stay at or above the Kotlin that
  AGP bundles; the Compose compiler plugin uses the same version.
- New Gradle: `./gradlew wrapper --gradle-version <v> --gradle-distribution-sha256-sum <sha>`
  (the sha256 is published next to each distribution on services.gradle.org), and
  update the `FROM gradle:<v>-jdk21` line in `docker/Dockerfile`.
- New SDK command-line tools: `CMDLINE_TOOLS` in `docker/Dockerfile`.

## Languages

Quiz speaks English, German (du and Sie), French and Spanish, picked in its ⋮
menu (`apps/quiz/DESIGN.md`, Languages); core/ui, core/desktop and the starter
carry the same languages. The translations were written by Claude in 2026-12
and have not had a native speaker's review. When text is added or changed:

- Every translatable string in `values/strings.xml` goes into `values-de`,
  `values-fr` and `values-es` in the same change; lint's MissingTranslation fails
  the build otherwise. Text that is only a format (`%1$s · %2$s`) or a name the
  same in every language is `translatable="false"`.
- German speaks with du in `values-de`. A string that speaks to the user (an
  imperative, du, dein) also goes into `values-de-rXF` with Sie, which holds
  only such strings. Nothing checks this, so look.
- French puts a no-break space (`\u00A0`) before : ; ? and ! and uses ’ for the
  apostrophe. French counts 0 as `one`, so its `one` forms keep the `%d`. French
  and Spanish plurals have a `many` form (round millions) that lint asks for,
  here the same as `other`.
- Desktop wording (`desktop/<app>/src/main/res`, "Click" for "Tap") needs every
  language too, the formal German included where the Android app has one;
  Quiz's `DesktopWordingTest` checks it.
- A new language: a `values-<code>` folder in each module above, an entry in
  Quiz's `ui/LanguageDialog.kt` with its name in `values/strings.xml`
  (untranslatable, in itself), and the desktop wording.

## Landing changes

Several sessions work on different quizzes at once (eb, 2026-12), so changes reach
`main` only through pull requests, never by merging into a local `main` and pushing it:

- Work on a branch of its own (a worktree when the main checkout is busy), push that
  branch and open a pull request against `main`. CI runs on it; merge when eb says so.
- Files every quiz change regenerates, above all `apps/quiz/samples/catalog.json`,
  are where branches collide: rebase the branch on `main`, rebuild the workbooks and
  regenerate the catalog there, never hand-merge the catalog.

## Conventions

- Kotlin official style, 4 spaces, trailing commas (`.editorconfig`).
- Packages: `io.github.ehb54.<app>` for apps, `io.github.ehb54.core.<module>` for
  the framework.
- Keep app build files minimal; anything two apps need moves to `build-logic/` or `core/`.
- Code an app's Android and desktop versions share either lives in `shared/<app>`
  (plain Kotlin) or stays in `apps/<app>` and is compiled for the desktop through
  the stand-ins; never copy it into `desktop/<app>`.
