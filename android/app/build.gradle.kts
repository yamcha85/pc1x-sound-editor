plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
    id("org.jetbrains.kotlin.plugin.compose")
}

val sourceCommit = System.getenv("PC1X_SOURCE_COMMIT")
    ?.takeIf { it.matches(Regex("[0-9a-f]{12}")) }
    ?: runCatching {
    val gitCommand = if (System.getProperty("os.name").startsWith("Windows", ignoreCase = true)) {
        "${System.getenv("ProgramFiles") ?: "C:\\Program Files"}\\Git\\cmd\\git.exe"
    } else "git"
    val gitProcess = ProcessBuilder(
        gitCommand, "-C", rootProject.projectDir.absolutePath,
        "rev-parse", "--short=12", "HEAD",
    ).redirectErrorStream(true)
    // The desktop app injects indexed Git config environment variables. Empty values
    // are dropped when Gradle launches a child process on Windows, leaving an invalid
    // GIT_CONFIG_COUNT and making git fail before it can report the revision.
    gitProcess.environment().keys.removeIf { it.startsWith("GIT_CONFIG_") }
    val process = gitProcess.start()
    val output = process.inputStream.bufferedReader().readText().trim()
    if (process.waitFor() == 0 && output.matches(Regex("[0-9a-f]{12}"))) output else {
        logger.warn("PC1X_SOURCE_COMMIT: git exited without a 12-character revision: $output")
        "unknown"
    }
}.getOrElse {
    logger.warn("PC1X_SOURCE_COMMIT: could not run git: ${it.message}")
    "unknown"
}

android {
    namespace = "it.giuseppe.pc1xcontrol"
    compileSdk = 35

    defaultConfig {
        applicationId = "it.giuseppe.pc1xcontrol"
        minSdk = 23
        targetSdk = 35
        versionCode = 1
        versionName = "0.1.0"
        buildConfigField("String", "SOURCE_COMMIT", "\"$sourceCommit\"")

        testInstrumentationRunner = "androidx.test.runner.AndroidJUnitRunner"
    }

    buildTypes {
        release {
            isMinifyEnabled = false
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    kotlinOptions {
        jvmTarget = "17"
    }
    buildFeatures {
        compose = true
        buildConfig = true
    }
    packaging {
        resources.excludes += "/META-INF/{AL2.0,LGPL2.1}"
    }
}

dependencies {
    implementation(platform("androidx.compose:compose-bom:2024.10.01"))
    implementation("androidx.activity:activity-compose:1.9.3")
    implementation("androidx.compose.material3:material3")
    implementation("androidx.compose.foundation:foundation")
    implementation("androidx.compose.ui:ui")
    implementation("androidx.lifecycle:lifecycle-runtime-compose:2.8.7")

    testImplementation("junit:junit:4.13.2")
    testImplementation("org.json:json:20240303")
    androidTestImplementation(platform("androidx.compose:compose-bom:2024.10.01"))
    androidTestImplementation("androidx.compose.ui:ui-test-junit4")
    androidTestImplementation("androidx.test.ext:junit:1.2.1")
    androidTestImplementation("androidx.test:runner:1.6.2")
    androidTestImplementation("org.mockito:mockito-android:5.23.0")
    debugImplementation("androidx.compose.ui:ui-test-manifest")
}
