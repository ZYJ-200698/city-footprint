(() => {
  const capacitor = window.Capacitor;
  const plugins = capacitor?.Plugins || {};
  const isNative = Boolean(capacitor?.isNativePlatform?.());

  function blobToBase64(blob) {
    return new Promise((resolve, reject) => {
      const reader = new FileReader();
      reader.onload = () => resolve(reader.result.split(',')[1]);
      reader.onerror = reject;
      reader.readAsDataURL(blob);
    });
  }

  async function shareBlob(blob, filename, title) {
    if (!isNative || !plugins.Filesystem || !plugins.Share) return false;
    const data = await blobToBase64(blob);
    const file = await plugins.Filesystem.writeFile({
      path: filename,
      data,
      directory: 'CACHE',
      recursive: true,
    });
    await plugins.Share.share({ title, text: title, url: file.uri, dialogTitle: title });
    return true;
  }

  async function getCurrentPosition() {
    if (!isNative || !plugins.Geolocation) return null;
    return plugins.Geolocation.getCurrentPosition({
      enableHighAccuracy: true,
      timeout: 12000,
      maximumAge: 60000,
    });
  }

  function hideSplash() {
    if (isNative) plugins.SplashScreen?.hide?.().catch?.(() => {});
  }

  function exitApp() {
    if (isNative) plugins.App?.exitApp?.();
  }

  if (isNative) {
    const platform = capacitor.getPlatform();
    document.documentElement.classList.add('native-app', `platform-${platform}`);
    plugins.StatusBar?.setStyle?.({ style: 'LIGHT' }).catch?.(() => {});
    plugins.App?.addListener?.('backButton', () => {
      window.dispatchEvent(new CustomEvent('native-back'));
    });
  }

  window.NativeApp = { isNative, platform: capacitor?.getPlatform?.() || 'web', shareBlob, getCurrentPosition, hideSplash, exitApp };
})();
