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
    ('versionCode = 1', 'versionCode = 3'),
    ('versionName = "1.0.0"', 'versionName = "1.0.2"'),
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

# Next 1.0.2: native Android PiP and bounded startup wait.
change("app/src/main/AndroidManifest.xml", [
    ("android:name=\".TubeActivity\"\n            android:enabled=", "android:name=\".TubeActivity\"\n            android:supportsPictureInPicture=\"true\"\n            android:enabled="),
])
change("app/src/main/res/layout/activity_main.xml", [
    ("    </FrameLayout>\n\n    <!-- First-run Setup Overlay -->", "        <Button\n            android:id=\"@+id/pip_button\"\n            android:layout_width=\"wrap_content\"\n            android:layout_height=\"wrap_content\"\n            android:layout_gravity=\"top|end\"\n            android:layout_margin=\"12dp\"\n            android:contentDescription=\"Abrir janela flutuante\"\n            android:text=\"PiP\"\n            android:visibility=\"gone\" />\n    </FrameLayout>\n\n    <!-- First-run Setup Overlay -->"),
])
change("app/src/main/java/com/geckoflux/media/GeckoMediaSessionManager.kt", [
    ("    fun hasActiveMediaSession(): Boolean = activeMediaSession != null", "    fun hasActiveMediaSession(): Boolean = activeMediaSession != null\n\n    fun isSessionPlaying(session: GeckoSession?): Boolean =\n        session != null && attachedSessions[session]?.isPlaying == true"),
])
change("app/src/main/java/com/geckoflux/BaseGeckoActivity.kt", [
    ("import android.content.ClipData", "import android.app.PictureInPictureParams\nimport android.content.res.Configuration\nimport android.graphics.Rect\nimport android.util.Rational\nimport android.content.ClipData"),
    ("        binding.setupTitleText.text = getString(R.string.setup_title, appName)", "        binding.setupTitleText.text = getString(R.string.setup_title, appName)\n        binding.pipButton.setOnClickListener { enterVideoPip(showError = true) }"),
    ("        if (isFullScreen) {\n            geckoSession?.exitFullScreen()\n        }\n    }\n\n    override fun onDestroy()", "        if (isFullScreen && !isInPictureInPictureMode) {\n            geckoSession?.exitFullScreen()\n        }\n    }\n\n    override fun onDestroy()"),
    ("        if (isFullScreen) {\n            binding.geckoContainer.setPadding(0, 0, 0, 0)", "        if (isFullScreen || isInPictureInPictureMode) {\n            binding.geckoContainer.setPadding(0, 0, 0, 0)"),
    ("            GeckoRuntimeManager.ensureExtensions(this, ublockListener)\n        } else {", "            GeckoRuntimeManager.ensureExtensions(this, ublockListener)\n            // Limit startup waiting; extension preparation continues independently.\n            binding.root.postDelayed({\n                if (!isFinishing && !isDestroyed && !pageLoaded) {\n                    binding.setupOverlay.visibility = View.GONE\n                    loadTargetUrl()\n                }\n            }, 2000L)\n        } else {"),
    ("        pageLoaded = true\n\n        val stateFileName", "        pageLoaded = true\n        binding.setupOverlay.visibility = View.GONE\n\n        val stateFileName"),
    ("        isFullScreen = fullScreen\n\n        val insetsController", "        isFullScreen = fullScreen\n        updatePipButton()\n\n        val insetsController"),
    ("    override fun onWindowFocusChanged(hasFocus: Boolean) {", "    private fun supportsVideoPip(): Boolean =\n        appType == AppType.TUBE &&\n            packageManager.hasSystemFeature(PackageManager.FEATURE_PICTURE_IN_PICTURE)\n\n    private fun updatePipButton() {\n        binding.pipButton.visibility =\n            if (supportsVideoPip() && isFullScreen && !isInPictureInPictureMode) View.VISIBLE\n            else View.GONE\n    }\n\n    private fun enterVideoPip(showError: Boolean = false): Boolean {\n        if (!supportsVideoPip() || !isFullScreen || isFinishing || isDestroyed ||\n            isInPictureInPictureMode) return false\n        val entered = try {\n            val rect = Rect()\n            val params = PictureInPictureParams.Builder()\n                .setAspectRatio(Rational(16, 9))\n            if (binding.geckoView.getGlobalVisibleRect(rect)) {\n                params.setSourceRectHint(rect)\n            }\n            enterPictureInPictureMode(params.build())\n        } catch (e: Exception) {\n            Log.w(\"BaseGeckoActivity\", \"Picture-in-picture unavailable\", e)\n            false\n        }\n        if (!entered && showError) {\n            Toast.makeText(this, \"Permita a janela flutuante nas configurações do Android.\", Toast.LENGTH_LONG).show()\n        }\n        return entered\n    }\n\n    override fun onUserLeaveHint() {\n        super.onUserLeaveHint()\n        if (GeckoMediaSessionManager.isSessionPlaying(geckoSession)) enterVideoPip()\n    }\n\n    override fun onPictureInPictureModeChanged(inPip: Boolean, newConfig: Configuration) {\n        super.onPictureInPictureModeChanged(inPip, newConfig)\n        updatePipButton()\n        updateLayoutInsets()\n    }\n\n    override fun onWindowFocusChanged(hasFocus: Boolean) {"),
    ("        if (hasFocus && isFullScreen) {", "        if (hasFocus && isFullScreen && !isInPictureInPictureMode) {"),
    ("                } else {\n                    isEnabled = false\n                    onBackPressedDispatcher.onBackPressed()", "                } else if (GeckoMediaSessionManager.isSessionPlaying(geckoSession)) {\n                    moveTaskToBack(true)\n                } else {\n                    isEnabled = false\n                    onBackPressedDispatcher.onBackPressed()"),
])
