pluginManagement { repositories { google(); mavenCentral(); gradlePluginPortal() } }
dependencyResolutionManagement {
    repositories {
        // Ink UI. -PinkUiRepo=<directory or URL> overrides the public repository, e.g. for a local build.
        maven {
            url = uri(providers.gradleProperty("inkUiRepo").getOrElse("https://dkarski.github.io/ink-shared/"))
            content { includeModule("dev.dkarski.ink", "ink-ui") }
        }
        google()
        mavenCentral()
    }
}
rootProject.name = "ink-ui-example"
