import java.util.Properties

plugins {
    alias(libs.plugins.android.application)
    alias(libs.plugins.kotlin.android)
    alias(libs.plugins.kotlin.compose)
    alias(libs.plugins.kotlin.serialization)
    alias(libs.plugins.roborazzi)
}

val keystoreProps = Properties().apply {
    val f = rootProject.file("keystore.properties")
    if (f.exists()) f.inputStream().use { load(it) }
}
/** Roborazzi screenshot tests are opt-in: ./gradlew testDebugUnitTest -Pscreenshots -Proborazzi.test.record=true */
val screenshots = providers.gradleProperty("screenshots").isPresent

val hasReleaseKey = rootProject.file("keystore/hands-release.jks").exists() && keystoreProps.getProperty("storePassword") != null

android {
    namespace = "app.hands"
    compileSdk = 35

    defaultConfig {
        applicationId = "app.hands"
        minSdk = 30
        targetSdk = 35
        versionCode = 8
        versionName = "1.6.1"
        vectorDrawables.useSupportLibrary = true
    }

    signingConfigs {
        if (hasReleaseKey) {
            create("release") {
                storeFile = rootProject.file("keystore/hands-release.jks")
                storePassword = keystoreProps.getProperty("storePassword")
                keyAlias = keystoreProps.getProperty("keyAlias", "hands")
                keyPassword = keystoreProps.getProperty("keyPassword")
            }
        }
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            proguardFiles(getDefaultProguardFile("proguard-android-optimize.txt"), "proguard-rules.pro")
            signingConfig = if (hasReleaseKey) signingConfigs.getByName("release") else signingConfigs.getByName("debug")
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlin { compilerOptions { jvmTarget.set(org.jetbrains.kotlin.gradle.dsl.JvmTarget.JVM_17) } }

    buildFeatures { compose = true; buildConfig = true }

    packaging {
        resources {
            excludes += setOf(
                "/META-INF/{AL2.0,LGPL2.1}",
                "/META-INF/INDEX.LIST",
                "/META-INF/io.netty.versions.properties",
                "/META-INF/DEPENDENCIES",
                "/META-INF/versions/**",
                "/META-INF/licenses/**",
                "/META-INF/LICENSE*",
                "/META-INF/NOTICE*",
            )
        }
    }
    testOptions {
        unitTests {
            isIncludeAndroidResources = true
            isReturnDefaultValues = true
            all { it.maxHeapSize = "3g" }
        }
    }
    if (screenshots) sourceSets.getByName("test").java.srcDir("src/screenshotTest/java")
    lint { abortOnError = true; checkReleaseBuilds = true }
}

configurations.matching { it.name.startsWith("test") || it.name.contains("UnitTest") }.configureEach {
    // The native-graphics runtime is only needed for pixel rendering (-Pscreenshots); layout/semantics smoke tests run in LEGACY mode.
    if (!screenshots) exclude(group = "org.robolectric", module = "nativeruntime-dist-compat")
}

dependencies {
    implementation(libs.androidx.core.ktx)
    implementation(libs.androidx.activity.compose)
    implementation(libs.androidx.lifecycle.runtime)
    implementation(libs.androidx.lifecycle.process)
    implementation(libs.androidx.datastore)
    implementation(platform(libs.compose.bom))
    implementation(libs.compose.ui)
    implementation(libs.compose.ui.graphics)
    implementation(libs.compose.foundation)
    implementation(libs.compose.material3)
    implementation(libs.ktor.server.cio)
    implementation(libs.slf4j.nop)
    implementation(libs.kotlinx.coroutines.android)
    implementation(libs.kotlinx.serialization.json)
    implementation(libs.jsch)
    implementation(libs.bouncycastle)
    implementation(libs.zxing)

    testImplementation(libs.junit)
    testImplementation(libs.sshd.core)
    testImplementation(libs.robolectric)
    testImplementation(platform(libs.compose.bom))
    testImplementation(libs.compose.ui.test)
    debugImplementation(libs.compose.ui.test.manifest)
    if (screenshots) {
        testImplementation(libs.roborazzi)
        testImplementation(libs.roborazzi.compose)
        testImplementation(libs.roborazzi.junit)
    }
    testImplementation(libs.kotlinx.coroutines.test)
}
