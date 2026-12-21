# Ink Shared

Small shared building blocks for Android apps on black-and-white E Ink screens, made for
[Mudita Kompakt](https://mudita.com) apps. This is an independent project, not an official Mudita one.
Apache 2.0.

| Part | What you get | Version |
|---|---|---|
| **Ink UI** | Two Jetpack Compose components that complement [MMD](https://github.com/mudita/MMD): `AppButton` and `DottedDivider` | [`ui/VERSION`](ui/VERSION) |
| **Ink Tools** | Python scripts: repeatable store screenshots, a behavior catalog for tests, and an SVG icon editor | [`tools/VERSION`](tools/VERSION) |

The two parts are versioned independently.

## Quick start: Ink UI

Requirements: minSdk 31, compileSdk 35, Kotlin 2.0.21 with the Compose compiler plugin.

In `settings.gradle.kts`:

```kotlin
dependencyResolutionManagement {
    repositories {
        maven {
            url = uri("https://dkarski.github.io/ink-shared/")
            content { includeModule("dev.dkarski.ink", "ink-ui") }
        }
        google()
        mavenCentral()
    }
}
```

In the app module:

```kotlin
dependencies {
    implementation("dev.dkarski.ink:ink-ui:0.2.0")
    implementation("com.mudita:MMD:1.0.2") // for ThemeMMD and the other MMD controls
}
```

Then:

```kotlin
ThemeMMD {
    Column {
        DottedDivider()
        AppButton(text = "Save", onClick = { save() }, enabled = canSave)
    }
}
```

- `DottedDivider(modifier)` is a decorative 1 dp separator in the outline colour.
- `AppButton(text, onClick, modifier, enabled)` is a 48 dp high, single-line button. It fills the width
  unless you pass a modifier, e.g. `Modifier.weight(1f)` in a `Row`. Use layout modifiers only. When disabled it
  draws a dotted border, keeps its accessible name and has no click action.

Colours and typography come from your theme. Navigation, strings and state stay in your app.
A complete app is in [`examples/ui-app`](examples/ui-app):

```sh
ui/gradlew -p examples/ui-app assembleDebug
```

## Ink Tools

Python 3.9+. Scripts are copied into your app and committed there, so the app does not depend on this repository
at run time.

```sh
git clone https://github.com/dkarski/ink-shared.git
python3 ink-shared/tools/install.py path/to/your-app
```

This writes `scripts/store_shots.py`, `scripts/ink_tools/` and `scripts/ink_tools.lock.json` (version and SHA-256
of every file). Run it again to update. It stops if an installed file was edited. To go back, check out an earlier
revision here and run its installer.

### Store screenshots

Takes 480 × 800 PNG screenshots with a demo status bar and a fixed clock. You need `adb`, Pillow
(`pip install Pillow`), a 480 × 800 test device or emulator (Android 12+), and two files of your own in `scripts/`.
Start from [`examples/store-shots`](examples/store-shots):

- `store_shots_config.py`: `APP` (the package of a test build, ending in `.test`), optional `TIME`
  (`YYYY-MM-DD HH:MM`) and `SHOTS`. Each shot has a `name` and optional `reset` arguments, `prepare(ui)` and `steps`.
- `uitest.py`: the same `APP`, plus `adb(*args)` returning text, `wake()`, `reset()`, `start()`, `kill()`,
  `shot(path_without_extension)` and whatever your steps call.

```sh
python3 scripts/store_shots.py --plan             # list the shots, no device
python3 scripts/store_shots.py --serial SERIAL    # capture to screenshots/store/
python3 scripts/store_shots.py --compare store/screenshots
```

A run changes the device clock, automatic time, demo mode and "stay awake while charging", and clears the data of
the `.test` app. The previous settings are restored after success, errors and Ctrl-C, and each restore step runs
even if another fails. The clock is set from your computer. If the process is killed or the cable is pulled,
reconnect and run with `--restore-time`, then check the other settings.

### Behavior catalog

`scripts/ink_tools/acceptance.py` links declared app behaviors to tests. The app owns `behaviors.json`: each entry
has a lowercase dotted ID, the expected outcome (`expect`) and required layers (`requires`: `jvm`, `system`,
`manual`). Bind a Kotlin test with `// behavior: settings.back` before `@Test fun`, or a flow in
`scripts/uitest.py` with `# behavior: settings.back`. `discover`, `render`, `results`, `junit` and `record` build
the catalog and a report. A binding alone is not evidence that a test ran.

### Icon editor

An offline HTML editor to compare 81 × 81 SVG icons and adjust the size and position of a glyph.
It runs from this repository and is not installed into apps.

```sh
python3 tools/icons/build.py examples/icons/clock.svg examples/icons/plus.svg -o editor.html
```

![Icon editor with two example icons](docs/icon-editor.png)

File requirements and the API are in [`tools/icons/README.md`](tools/icons/README.md).

## Development

Requirements: JDK 17 or 21 and Android SDK 35 (set `ANDROID_HOME`).

```sh
python3 -B -m unittest discover -s tools
ui/gradlew -p ui testDebugUnitTest publishPilotPublicationToMavenRepository
```

The second command writes a Maven repository to `ui/build/pilot`. To try local Ink UI sources in your app:

```sh
./gradlew --include-build path/to/ink-shared/ui :app:assembleDebug
```

To test the built artifact instead, point your repository entry at `ui/build/pilot`.

## Releasing

Raise the version of the part you changed only. A published version is never replaced. Ink UI artifacts are served
from the `maven` branch by GitHub Pages: add the new version directory and update `maven-metadata.xml` and its
checksums, keeping earlier versions. Tag releases `ui-vX.Y.Z` or `tools-vX.Y.Z`.
