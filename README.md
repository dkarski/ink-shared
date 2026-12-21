# Ink Shared

Android Compose components and Python tools derived from ink-app-template a796e30
under Apache 2.0. Keep credentials, product data and machine paths out of Git.
Each directory owns its version. Change only the version of the component you deliver.

## Ink UI

Use JDK 17, Android SDK 35 and Gradle 8.10.2 with dependencies already cached
for offline work. Applications supply ThemeMMD, content and actions.

### Components in 0.2.0

Use your own ThemeMMD (tested with com.mudita:MMD:1.0.2). Keep a direct
MMD dependency for your theme and other MMD controls. Ink UI takes its
colours and typography from the current composition.

```kotlin
import dev.dkarski.ink.ui.AppButton
import dev.dkarski.ink.ui.DottedDivider

// Inside a themed Column, with a localized label and caller-owned state:
DottedDivider()
AppButton(text = label, onClick = onSave, enabled = canSave)
```

DottedDivider(modifier) draws a decorative 1 dp high separator in the
outline colour. AppButton is a 48 dp high, single-line action. A supplied
modifier replaces its default fillMaxWidth(), so a Row can pass
Modifier.weight(1f). Use layout modifiers only. The enabled button delegates
to ButtonMMD. The disabled button keeps the full accessible name, has no
click action and draws a dotted border. Keep navigation, resources, state,
action selection and header spacing in the app.

Run `gradle -p ui testDebugUnitTest` with Robolectric 4.14.1. For offline
tests add `--offline -ProbolectricDir=/path/to/jars` with both instrumented
Android jars (12-robolectric-7732740-i7 and 15-robolectric-12650502-i7)
directly in that directory. The JVM test covers layout and semantics.
Check physical display refresh and assistive feedback separately.

### Consumer setup (once)

Keep a single concrete dependency in the app module, for example
`implementation("dev.dkarski.ink:ink-ui:0.2.0")`. Inside the existing
`dependencyResolutionManagement.repositories` in settings.gradle.kts add this
before the usual repositories. Keep Google and Maven Central for dependencies.

```kotlin
providers.gradleProperty("inkUiRepo").orNull?.let { repo ->
    maven {
        metadataSources { gradleMetadata() }
        url = uri(repo)
        content { includeModule("dev.dkarski.ink", "ink-ui") }
    }
}
```

Set shell variable UI to the absolute path of this checkout's ui directory.
Pass paths per invocation. Leave settings free of automatic source discovery.

### Edit and test against sources

From the app root run this after each change, including after reverting an edit.

```sh
./gradlew --offline --include-build "$UI" :app:assembleDebug
```

Gradle matches the project group and root project name to the module.
This overrides even a missing or different pin for that invocation.
Use the same flag with the relevant consumer tests. No version edit is needed.
Omit the flag for acceptance against the actual release AAR.

### Prepare and verify a local version

Choose an unused ui/VERSION for changed content. Record the source revision
and AAR checksum with the trial. Keep earlier versions for rollback.
From the app root run the following with Gradle 8.10.2 on PATH.

```sh
gradle --offline -p "$UI" publishPilotPublicationToMavenRepository
REPO="$UI/build/pilot"
./gradlew --offline -PinkUiRepo="$REPO" :app:assembleDebug
```

The first command writes only to a file repository under build. A clean can
remove it. To test independently, copy the whole repository to an empty
directory outside the checkout and point REPO there. Include the .module
metadata for the Compose BOM and retain both versions. Update or roll back
by changing the app pin and repeating the consumer command and tests without
`--include-build`. When adopting a new API, keep the call-site
migration reversible. Returning to 0.1.0 requires restoring the app's own
button and imports together with the pin. DottedDivider is unchanged.
If resolution fails, check the exact coordinate, repository
root and cached dependencies. Never substitute sources to pass this check.

## Ink Tools

Edit the engine and adapter here, increment tools/VERSION independently and
deliver both from one revision. Keep configuration and lazy UI imports in
the product. The installed files are scripts/store_shots.py and
scripts/ink_tools/{__init__.py,store_shots.py}. The delivery helper records
the version and SHA-256 hashes in scripts/ink_tools.lock.json. Verify the
previous manifest before replacement. Stop on local edits. To revert, use
the same delivery process with the earlier revision. Never edit installed
copies by hand. Compare `python3 scripts/store_shots.py --plan` before and
after delivery. Running the app's script requires no separate Ink package.

### Store shots contract

Run `python3 -B -m unittest discover -s tools` here with Python 3.9+.
The tests need no device or installed package. Version 0.1.1 keeps the
test app and screenshot size checks active under Python optimization.

The adapter calls `main(root, config, load_ui)`. The root is the consumer
directory. Default output is screenshots/store there. Explicit paths are
relative to the caller's working directory. Keep store_shots_config.py
importable without a device. Supply APP (the test package), optional TIME
(YYYY-MM-DD HH:MM) and ordered SHOTS dictionaries with a unique name
without extension. For each selected shot the engine calls reset with the
optional reset keyword arguments, optional prepare(ui), wake, start, each
callback in steps with ui, then shot(path without extension).

Use `--plan` and optional `--only 01 03` (two-character prefixes) offline.
`--compare DIR` compares PNGs in the output directory against DIR, using
Pillow for pixel comparisons. Review GONE lines separately.
Neither mode calls load_ui. Capture requires Pillow, adb and explicit
`--serial`. After setting ANDROID_SERIAL the adapter imports the product's
uitest module, which supplies matching APP ending in .test, adb(*args)
returning text, the operations above and kill(). Keep product-specific
callback dependencies there. Each shot must write a 480×800 PNG.

## Future distribution

Local preparation does not make an artifact publicly available. Before
shipping consumers, make the pinned UI version available from a public
repository without credentials, then verify a fresh clone without local
overrides or sibling sources. Keep Tools sources and their manifest in
the consumer. No remote destination is configured by this build.

### Behavior catalog (Ink Tools 0.2.0)

The delivery also includes `scripts/ink_tools/acceptance.py`. The app owns
`behaviors.json`, native tests and its runner. Each declaration has a unique
lowercase dotted ID, an expected outcome (`expect`) and required layers
(`requires`, a nonempty subset of jvm, system, manual). Put
`// behavior: settings.back` immediately before a Kotlin JUnit `@Test fun`
in a matching top-level class/file under app/src/test. Use
`# behavior: settings.back` just before the corresponding top-level function
in scripts/uitest.py. The app must expose that flow by name.

`discover(root)` reads bindings without importing device code. `render`
generates a deterministic catalog. `results` starts every check as not-run.
Use `junit` only with XML from the current invocation and `record` for named
flows or explicit human observations. A binding is not evidence of execution.
Run `python3 -B -m unittest discover -s tools` before delivery.

### Icon studio (Ink Tools 0.3.0)

[Build a local SVG workbench](tools/icons/README.md) with one or more
framed projects. The shared preview supports comparison pages, grid overlays,
position swaps and original-size inspection. The editor measures coverage
and bounds, adjusts the glyph and exports SVG. A project can supply its own
geometry panel and local reference images. Keep private reference sets,
project-specific design decisions and generated HTML outside this repository.
This is a source tool for authors. The app delivery list is unchanged.
