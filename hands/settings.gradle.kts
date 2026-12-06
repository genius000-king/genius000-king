pluginManagement {
    repositories {
        google()
        mavenCentral()
        gradlePluginPortal()
    }
}
dependencyResolutionManagement {
    repositoriesMode.set(RepositoriesMode.FAIL_ON_PROJECT_REPOS)
    repositories {
        google()
        // Test-only: Robolectric's native graphics runtime (for screenshot tests) is rate-limited
        // on repo.maven.apache.org from some networks; fetch that one artifact from Google's
        // official Maven Central mirror instead.
        exclusiveContent {
            forRepository {
                maven("https://maven-central.storage-download.googleapis.com/maven2") { name = "CentralGcsMirror" }
            }
            filter { includeModule("org.robolectric", "nativeruntime-dist-compat") }
        }
        mavenCentral()
    }
}
rootProject.name = "hands"
include(":app")
