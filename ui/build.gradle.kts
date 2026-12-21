plugins {
    id("com.android.library") version "8.7.3"
    id("org.jetbrains.kotlin.android") version "2.0.21"
    id("org.jetbrains.kotlin.plugin.compose") version "2.0.21"
    `maven-publish`
}

group = "dev.dkarski.ink"
version = file("VERSION").readText().trim()

android {
    namespace = "dev.dkarski.ink.ui"
    compileSdk = 35
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions { jvmTarget = "17" }  // same bytecode on JDK 17 and 21
    defaultConfig { minSdk = 31 }
    buildFeatures { compose = true }
    testOptions.unitTests.isIncludeAndroidResources = true
    publishing { singleVariant("release") }
}
dependencies {
    debugRuntimeOnly("androidx.profileinstaller:profileinstaller:1.4.1")
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.14.1")
    testImplementation("androidx.activity:activity-compose:1.10.1")

    api(platform("androidx.compose:compose-bom:2024.12.01"))
    api("androidx.compose.ui:ui")
    implementation("com.mudita:MMD:1.0.2")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.material3:material3")
}
publishing {
    repositories { maven { url = layout.buildDirectory.dir("pilot").get().asFile.toURI() } }
    publications {
        register<MavenPublication>("pilot") {
            afterEvaluate { from(components["release"]) }
        }
    }
}

tasks.withType<Test>().configureEach {
    providers.gradleProperty("robolectricDir").orNull?.let {
        systemProperty("robolectric.dependency.dir", it)
    }
}
