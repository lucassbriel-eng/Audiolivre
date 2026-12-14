from pathlib import Path
import sys

root = Path(sys.argv[1])

def change(path, pairs):
    file = root / path
    data = file.read_text(encoding="utf-8")
    for old, new in pairs:
        if old not in data:
            raise RuntimeError(f"Trecho esperado não encontrado em {path}: {old}")
        data = data.replace(old, new)
    file.write_text(data, encoding="utf-8")

change("app/build.gradle.kts", [
    ('versionCode = 1', 'versionCode = 2'),
    ('versionName = "1.0.0"', 'versionName = "1.0.1"'),
    ('    buildFeatures {', '    packaging {\n        jniLibs {\n            useLegacyPackaging = true\n        }\n    }\n\n    buildFeatures {'),
    ('applicationId = "com.geckoflux.tube"', 'applicationId = "br.com.audiolivre.next"'),
    ('manifestPlaceholders["appName"] = "GeckoTube"', 'manifestPlaceholders["appName"] = "Áudio Livre Next"'),
])
change("app/src/youtube/res/values/strings.xml", [
    ('>GeckoTube<', '>Áudio Livre Next<'),
])
change("app/src/main/res/values/strings.xml", [
    ('>GeckoTube<', '>Áudio Livre Next<'),
    ('Setting up %1$s', 'Preparando %1$s'),
    ('Checking ad-blocker status…', 'Verificando bloqueador de anúncios…'),
    ('Downloading uBlock Origin ad-blocker…', 'Baixando o uBlock Origin…'),
    ('Configuring uBlock Origin in browser engine…', 'Configurando o bloqueador de anúncios…'),
])
change("app/src/main/AndroidManifest.xml", [
    ('android:allowBackup="true"', 'android:allowBackup="false" android:usesCleartextTraffic="false"'),
])
# O roteador mantém o fluxo de login no motor Gecko. Exigir HTTPS para páginas de autenticação.
change("app/src/main/java/com/geckoflux/navigation/NavigationRouter.kt", [
    ('if (isGoogleAuthHost(host)) {', 'if (isGoogleAuthHost(host) && scheme == "https") {'),
])
# Preservar os avisos de confirmação do site e evitar cliques automáticos em diálogos genéricos.
change("app/src/main/assets/extensions/dark_theme/background_play.js", [
    ('        dismissConfirmDialog();', '        // Confirmações ficam a cargo do usuário.'),
    ('        pressActivityKey();', '        // Não simular atividade do usuário.'),
])
