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
        // Robolectric native runtime (screenshot tests) and Bouncy Castle are rate-limited
        // on repo.maven.apache.org from some networks; fetch them from Google's
        // official Maven Central mirror instead (same artifacts).
        exclusiveContent {
            forRepository {
                maven("https://maven-central.storage-download.googleapis.com/maven2") { name = "CentralGcsMirror" }
            }
            filter {
                includeModule("org.robolectric", "nativeruntime-dist-compat")
                includeGroup("org.bouncycastle")
            }
        }
        mavenCentral()
    }
}
rootProject.name = "hands"
include(":app")
