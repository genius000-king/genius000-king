# ---- Hands R8 rules -------------------------------------------------------

# JSch resolves ciphers, kex, MACs, key types and auth methods by class NAME at runtime
# (Class.forName on strings from its config map): everything must keep its name.
-keep class com.jcraft.jsch.** { *; }
-dontwarn com.jcraft.jsch.**
-dontwarn org.ietf.jgss.**
-dontwarn com.sun.jna.**
-dontwarn org.apache.logging.log4j.**
-dontwarn org.bouncycastle.**
-dontwarn javax.security.auth.**

# Ktor server (CIO engine, routing, pipelines use ServiceLoader/reflective lookups and volatile field updaters).
-keep class io.ktor.** { *; }
-keepclassmembers class io.ktor.** { volatile <fields>; }
-dontwarn io.ktor.**
-dontwarn java.lang.management.**
-dontwarn org.slf4j.**
-dontwarn org.slf4j.impl.**

# kotlinx.serialization / coroutines (their own consumer rules cover the rest).
-keepattributes *Annotation*, InnerClasses, Signature, EnclosingMethod
-keep class kotlinx.serialization.json.** { *; }
-dontwarn kotlinx.serialization.**
-keepclassmembers class kotlinx.coroutines.** { volatile <fields>; }

# Accessibility service / services / activities are kept via the manifest. Keep our entry points explicitly anyway.
-keep class app.hands.device.HandsAccessibilityService { *; }
-keep class app.hands.service.HandsService { *; }
-keep class app.hands.HandsApp { *; }
