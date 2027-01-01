const navItems = [...document.querySelectorAll('.nav-item')];
const pages = [...document.querySelectorAll('.page')];
const pageTitle = document.getElementById('page-title');
const toast = document.getElementById('toast');
let toastTimer;

function showToast(message) {
  toast.textContent = message;
  toast.classList.add('show');
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), 2200);
}

function showPage(pageName) {
  const target = document.querySelector(`[data-page-panel="${pageName}"]`);
  if (!target) return;

  navItems.forEach(item => item.classList.toggle('active', item.dataset.page === pageName));
  pages.forEach(page => page.classList.toggle('active', page.dataset.pagePanel === pageName));
  pageTitle.textContent = target.querySelector('.page-intro h2')?.textContent
    || target.querySelector('.hero-panel h2')?.textContent
    || navItems.find(item => item.dataset.page === pageName)?.textContent.trim()
    || 'Karaoke Studio';

  if (pageName === 'playback') pageTitle.textContent = 'Playback';
  if (pageName === 'media') pageTitle.textContent = 'Media Loader';
  window.scrollTo({ top: 0, behavior: 'smooth' });
}

navItems.forEach(item => item.addEventListener('click', () => showPage(item.dataset.page)));
document.querySelectorAll('[data-go]').forEach(button => button.addEventListener('click', () => showPage(button.dataset.go)));

const fileInput = document.getElementById('file-input');
const dropZone = document.getElementById('drop-zone');
const mediaPlayer = document.getElementById('media-player');
const playToggle = document.getElementById('play-toggle');
const seek = document.getElementById('seek');
seek.step = '0.001';
const elapsed = document.getElementById('elapsed');
const duration = document.getElementById('duration');
const volume = document.getElementById('volume');
let currentObjectUrl = null;
const nowPlayingDetails = document.getElementById('now-playing-details');
const nowPlayingStatus = document.getElementById('now-playing-status');
const nowPlayingTrack = document.getElementById('now-playing-track');

function formatTime(seconds) {
  if (!Number.isFinite(seconds)) return '00:00';
  const minutes = Math.floor(seconds / 60);
  const remainingSeconds = Math.floor(seconds % 60);
  return `${String(minutes).padStart(2, '0')}:${String(remainingSeconds).padStart(2, '0')}`;
}

let desktopApiAvailable = window.location.port === '5001';
let desktopMediaLoaded = false;
let isSeekDragging = false;
let seekLockUntil = 0;
let seekElapsedLockUntil = 0;
let desktopDurationSeconds = 0;
const webSplash = document.getElementById('web-splash');
const webSplashMessage = document.getElementById('web-splash-message');
const webSplashProgress = document.getElementById('web-splash-progress-bar');
const webSplashPercent = document.getElementById('web-splash-percent');
const webSplashCancel = document.getElementById('web-splash-cancel');

document.getElementById('web-splash-cancel').addEventListener('click', async () => {
  try {
    await desktopApi('/splash/cancel', { method: 'POST', body: '{}' });
  } catch (error) {
    showToast(error.message);
  }
});

async function desktopApi(path, options = {}) {
  const response = await fetch(`/api/desktop${path}`, {
    ...options,
    headers: { 'Content-Type': 'application/json', ...(options.headers || {}) }
  });
  if (!response.ok) {
    const payload = await response.json().catch(() => ({}));
    throw new Error(payload.error || `Desktop API request failed (${response.status})`);
  }
  return response.json();
}

async function refreshDesktopStatus() {
  try {
    const status = await desktopApi('/status');
    desktopApiAvailable = true;
    const splash = status.splash;
    if (splash?.visible) {
      webSplash.classList.add('visible');
      webSplashMessage.textContent = splash.message || 'Working...';
      webSplashProgress.style.width = `${splash.progress || 0}%`;
      webSplashPercent.textContent = `${splash.progress || 0}%`;
      webSplashCancel.hidden = !splash.cancellable;
    } else {
      webSplash.classList.remove('visible');
    }
    const seekLocked = isSeekDragging || Date.now() < seekLockUntil;
    if (Date.now() >= seekElapsedLockUntil) {
      elapsed.textContent = formatTime(status.time_ms / 1000);
    }
    duration.textContent = formatTime(status.length_ms / 1000);
    desktopDurationSeconds = status.length_ms / 1000;
    if (!seekLocked) seek.value = status.position;
    seek.max = 1;
    volume.value = status.volume;
    volumeLevel.textContent = `${status.volume}%`;
    muteToggle.textContent = status.muted ? '🔇' : '🔊';
    muteToggle.setAttribute('aria-pressed', String(status.muted));
    muteToggle.setAttribute('aria-label', status.muted ? 'Unmute' : 'Mute');
    playToggle.textContent = status.playing ? 'Ⅱ Pause' : '▶ Play';
    if (status.path) {
      desktopMediaLoaded = true;
      nowPlayingStatus.textContent = 'NOW PLAYING';
      nowPlayingTrack.textContent = status.path;
      if (status.url) {
        if (mediaPlayer.src !== status.url) {
          mediaPlayer.muted = true;
          mediaPlayer.src = status.url;
          mediaPlayer.load();
        }
        if (!isSeekDragging && Number.isFinite(mediaPlayer.duration)) {
          const desiredTime = status.time_ms / 1000;
          if (Math.abs(mediaPlayer.currentTime - desiredTime) > 1.5) {
            mediaPlayer.currentTime = desiredTime;
          }
        }
        if (status.playing && mediaPlayer.paused) {
          mediaPlayer.play().catch(() => {});
        } else if (!status.playing && !mediaPlayer.paused) {
          mediaPlayer.pause();
        }
      }
    } else {
      desktopMediaLoaded = false;
      nowPlayingStatus.textContent = 'NO MEDIA LOADED';
      nowPlayingTrack.textContent = '';
    }
    if (Number.isFinite(status.db_level)) {
      const level = Math.max(0, Math.min(100, ((status.db_level + 80) / 80) * 100));
      audioMeterBar.style.width = `${level}%`;
      audioMeterReading.textContent = `${status.db_level.toFixed(1)} dBFS`;
    }
  } catch (error) {
    desktopApiAvailable = false;
  }
}

async function resolveAbsoluteFilePath(file) {
  if (file?.path) return file.path;
  if (file?.nativePath) return file.nativePath;
  if (file?.absolutePath) return file.absolutePath;

  const bridge = window.KaraokeDesktop;
  if (bridge && typeof bridge.resolveMediaPath === 'function') {
    try {
      const resolved = await bridge.resolveMediaPath({
        name: file.name,
        size: file.size,
        lastModified: file.lastModified
      });
      if (typeof resolved === 'string' && resolved.trim()) return resolved;
      if (typeof resolved?.path === 'string' && resolved.path.trim()) return resolved.path;
    } catch (error) {
      console.warn('Desktop media path bridge failed', error);
    }
  }

  if (window.pywebview?.api && typeof window.pywebview.api.resolve_media_path === 'function') {
    try {
      const resolved = await window.pywebview.api.resolve_media_path(
        file.name,
        file.size,
        file.lastModified
      );
      if (typeof resolved === 'string' && resolved.trim()) return resolved;
      if (typeof resolved?.path === 'string' && resolved.path.trim()) return resolved.path;
    } catch (error) {
      console.warn('pywebview media path bridge failed', error);
    }
  }

  return null;
}

async function loadLocalFile(file) {
  if (!file || (!file.type.startsWith('audio/') && !file.type.startsWith('video/'))) {
    showToast('Choose a supported audio or video file');
    return;
  }

  if (currentObjectUrl) URL.revokeObjectURL(currentObjectUrl);
  currentObjectUrl = URL.createObjectURL(file);
  mediaPlayer.src = currentObjectUrl;
  mediaPlayer.classList.toggle('has-video', file.type.startsWith('video/'));
  mediaPlayer.load();
  nowPlayingTrack.textContent = file.name;
  nowPlayingStatus.textContent = 'NOW PLAYING';
  const absolutePath = await resolveAbsoluteFilePath(file);
  if (absolutePath) nowPlayingTrack.textContent = absolutePath;
  seek.value = 0;
  elapsed.textContent = '00:00';
  duration.textContent = '00:00';
  showPage('media');
  showToast(`${file.name} loaded`);
}

async function chooseNativeLocalMedia() {
  try {
    const result = await desktopApi('/media/choose', { method: 'POST', body: '{}' });
    if (result.cancelled) return;
    if (!result.path) throw new Error('The selected file could not be opened');
    desktopApiAvailable = true;
    desktopMediaLoaded = true;
    nowPlayingStatus.textContent = 'NOW PLAYING';
    nowPlayingTrack.textContent = result.path;
    if (result.url) {
      mediaPlayer.muted = true;
      mediaPlayer.src = result.url.startsWith('http') ? result.url : `http://127.0.0.1:5001${result.url}`;
      mediaPlayer.load();
    }
    showPage('media');
    showToast(`${result.path} loaded`);
    return;
  } catch (error) {
    showToast(error.message || 'The desktop file chooser could not open');
    if (!window.location.port || window.location.port === '5000') {
      fileInput.click();
    }
  }
}

dropZone.addEventListener('click', () => chooseNativeLocalMedia());
dropZone.addEventListener('keydown', event => {
  if (event.key === 'Enter' || event.key === ' ') {
    event.preventDefault();
    chooseNativeLocalMedia();
  }
});
dropZone.addEventListener('dragover', event => {
  event.preventDefault();
  dropZone.classList.add('dragover');
});
dropZone.addEventListener('dragleave', () => dropZone.classList.remove('dragover'));
dropZone.addEventListener('drop', event => {
  event.preventDefault();
  dropZone.classList.remove('dragover');
  loadLocalFile(event.dataTransfer.files[0]);
});
fileInput.addEventListener('change', () => {
  loadLocalFile(fileInput.files[0]);
  fileInput.value = '';
});

async function loadMediaUrl(url) {
  let parsedUrl;
  try {
    parsedUrl = new URL(url);
  } catch (error) {
    showToast('Enter a valid http or https URL');
    return;
  }

  if (!['http:', 'https:'].includes(parsedUrl.protocol)) {
    showToast('Enter a valid http or https URL');
    return;
  }

  const youtubeHosts = ['youtube.com', 'www.youtube.com', 'm.youtube.com', 'youtu.be'];
  const loadButton = document.getElementById('load-url');
  loadButton.disabled = true;

  try {
    try {
      await desktopApi('/media/url', {
        method: 'POST',
        body: JSON.stringify({ url })
      });
      desktopApiAvailable = true;
      desktopMediaLoaded = true;
      nowPlayingStatus.textContent = 'NOW PLAYING';
      nowPlayingTrack.textContent = url;
      showToast('Desktop download started');
      return;
    } catch (error) {
      desktopApiAvailable = false;
    }

    let playableUrl = url;
    if (youtubeHosts.includes(parsedUrl.hostname)) {
      loadButton.textContent = 'Downloading...';
      const response = await fetch('/api/load-url', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url })
      });
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || 'The URL could not be loaded');
      playableUrl = result.url;
    }

    if (currentObjectUrl) URL.revokeObjectURL(currentObjectUrl);
    mediaPlayer.classList.toggle('has-video', true);
    mediaPlayer.src = playableUrl;
    mediaPlayer.load();
    nowPlayingStatus.textContent = 'NOW PLAYING';
    nowPlayingTrack.textContent = url;
    seek.value = 0;
    elapsed.textContent = '00:00';
    duration.textContent = '00:00';
    showPage('media');
    showToast('Media URL loaded');
  } catch (error) {
    showToast(error.message || 'The media URL could not be loaded');
  } finally {
    loadButton.disabled = false;
    loadButton.textContent = 'Download and Load';
  }
}

document.getElementById('load-url').addEventListener('click', () => {
  const url = document.getElementById('media-url').value.trim();
  if (!url) {
    showToast('Paste a media URL first');
    return;
  }
  loadMediaUrl(url);
});

playToggle.addEventListener('click', async () => {
  try {
    const status = await desktopApi(
      playToggle.textContent.includes('Pause') ? '/playback/pause' : '/playback/play',
      { method: 'POST', body: '{}' }
    );
    desktopApiAvailable = true;
    desktopMediaLoaded = Boolean(status.path);
    playToggle.textContent = status.playing ? 'Ⅱ Pause' : '▶ Play';
    if (status.path) {
      nowPlayingStatus.textContent = 'NOW PLAYING';
      nowPlayingTrack.textContent = status.path;
    }
    return;
  } catch (error) {
    desktopApiAvailable = false;
  }
  if (!desktopMediaLoaded && !mediaPlayer.src) {
    showToast('Load a media file first');
    return;
  }

  if (mediaPlayer.paused) {
    try {
      await mediaPlayer.play();
    } catch (error) {
      showToast('Playback could not start');
    }
  } else {
    mediaPlayer.pause();
  }
});

let audioContext = null;
let audioAnalyser = null;
let audioData = null;
let meterAnimationFrame = null;
const audioMeterBar = document.getElementById('audio-meter-bar');
const audioMeterReading = document.getElementById('audio-meter-reading');

function ensureAudioAnalyser() {
  if (audioAnalyser) return;
  const AudioContextClass = window.AudioContext || window.webkitAudioContext;
  if (!AudioContextClass) return;
  audioContext = new AudioContextClass();
  const source = audioContext.createMediaElementSource(mediaPlayer);
  audioAnalyser = audioContext.createAnalyser();
  audioAnalyser.fftSize = 2048;
  audioAnalyser.smoothingTimeConstant = 0.75;
  source.connect(audioAnalyser);
  audioAnalyser.connect(audioContext.destination);
  audioData = new Uint8Array(audioAnalyser.fftSize);
  updateAudioMeter();
}

function updateAudioMeter() {
  if (!audioAnalyser || !audioData) return;
  audioAnalyser.getByteTimeDomainData(audioData);
  let sumSquares = 0;
  for (const sample of audioData) {
    const normalized = (sample - 128) / 128;
    sumSquares += normalized * normalized;
  }
  const rms = Math.sqrt(sumSquares / audioData.length);
  const dbfs = rms > 0 ? 20 * Math.log10(rms) : -Infinity;
  const level = Math.max(0, Math.min(100, ((dbfs + 60) / 60) * 100));
  audioMeterBar.style.width = `${level}%`;
  audioMeterReading.textContent = Number.isFinite(dbfs) ? `${dbfs.toFixed(1)} dBFS` : '-∞ dBFS';
  meterAnimationFrame = requestAnimationFrame(updateAudioMeter);
}

mediaPlayer.addEventListener('play', () => {
  ensureAudioAnalyser();
  if (audioContext?.state === 'suspended') audioContext.resume();
});

mediaPlayer.addEventListener('loadedmetadata', () => {
  duration.textContent = formatTime(mediaPlayer.duration);
  if (!desktopApiAvailable) seek.max = mediaPlayer.duration;
});
mediaPlayer.addEventListener('timeupdate', () => {
  if (desktopApiAvailable) return;
  elapsed.textContent = formatTime(mediaPlayer.currentTime);
  seek.value = mediaPlayer.currentTime;
});
mediaPlayer.addEventListener('play', () => {
  playToggle.textContent = 'Ⅱ Pause';
  playToggle.setAttribute('aria-label', 'Pause');
});
mediaPlayer.addEventListener('pause', () => {
  playToggle.textContent = '▶ Play';
  playToggle.setAttribute('aria-label', 'Play');
  if (audioMeterBar) {
    audioMeterBar.style.width = '0';
  }
  if (audioMeterReading) {
    audioMeterReading.textContent = '-∞ dBFS';
  }
});
mediaPlayer.addEventListener('ended', () => {
  playToggle.textContent = '▶ Play';
  playToggle.setAttribute('aria-label', 'Play');
});
mediaPlayer.addEventListener('error', () => {
  showToast('This file could not be played by the browser');
  nowPlayingStatus.textContent = 'NO MEDIA LOADED';
  nowPlayingTrack.textContent = '';
});

const volumeLevel = document.getElementById('volume-level');
volume.addEventListener('input', async () => {
  if (desktopApiAvailable) {
    try {
      await desktopApi('/playback/volume', {
        method: 'POST',
        body: JSON.stringify({ volume: Number(volume.value) })
      });
    } catch (error) {
      showToast(error.message);
    }
  }
  mediaPlayer.volume = Number(volume.value) / 100;
  mediaPlayer.muted = false;
  volumeLevel.textContent = `${volume.value}%`;
  updateMuteButton();
});
mediaPlayer.volume = Number(volume.value) / 100;

const muteToggle = document.getElementById('mute-toggle');
let volumeBeforeMute = Number(volume.value);

function updateMuteButton() {
  const muted = mediaPlayer.muted || Number(volume.value) === 0;
  muteToggle.textContent = muted ? '🔇' : '🔊';
  muteToggle.setAttribute('aria-label', muted ? 'Unmute' : 'Mute');
  muteToggle.setAttribute('aria-pressed', String(muted));
  muteToggle.title = muted ? 'Unmute' : 'Mute';
}

muteToggle.addEventListener('click', async () => {
  let muted;
  if (mediaPlayer.muted || Number(volume.value) === 0) {
    const restoreVolume = volumeBeforeMute > 0 ? volumeBeforeMute : 80;
    volume.value = restoreVolume;
    mediaPlayer.volume = restoreVolume / 100;
    mediaPlayer.muted = false;
    muted = false;
  } else {
    volumeBeforeMute = Number(volume.value);
    mediaPlayer.muted = true;
    muted = true;
  }
  if (desktopApiAvailable) {
    try {
      await desktopApi('/playback/mute', {
        method: 'POST',
        body: JSON.stringify({ muted })
      });
    } catch (error) {
      showToast(error.message);
    }
  }
  volumeLevel.textContent = `${mediaPlayer.muted ? 0 : volume.value}%`;
  updateMuteButton();
});

const stopTrack = document.getElementById('stop-track');
stopTrack.addEventListener('click', () => {
  if (desktopApiAvailable) {
    desktopApi('/playback/stop', { method: 'POST', body: '{}' })
      .then(status => {
        seekLockUntil = Date.now() + 2500;
        seek.value = 0;
        elapsed.textContent = '00:00';
        seekElapsedLockUntil = Date.now() + 2500;
        duration.textContent = formatTime(status.length_ms / 1000);
        desktopDurationSeconds = status.length_ms / 1000;
        mediaPlayer.pause();
        mediaPlayer.currentTime = 0;
      })
      .catch(error => showToast(error.message));
    return;
  }
  mediaPlayer.pause();
  mediaPlayer.currentTime = 0;
  seek.value = 0;
  elapsed.textContent = '00:00';
});

const mediaSession = document.getElementById('media-session');
const restoreVideo = document.getElementById('restore-video');
restoreVideo.addEventListener('click', async () => {
  mediaSession.classList.remove('video-expanded');
  if (document.fullscreenElement) await document.exitFullscreen();
});

document.getElementById('rewind-track').addEventListener('click', () => {
  if (desktopApiAvailable) {
    desktopApi('/playback/jump', { method: 'POST', body: JSON.stringify({ ms: -10000 }) })
      .then(status => {
        seekLockUntil = Date.now() + 500;
        seek.value = status.position;
        elapsed.textContent = formatTime(status.time_ms / 1000);
      })
      .catch(error => showToast(error.message));
    return;
  }
  if (!mediaPlayer.src) return;
  mediaPlayer.currentTime = Math.max(0, mediaPlayer.currentTime - 10);
});

document.getElementById('forward-track').addEventListener('click', () => {
  if (desktopApiAvailable) {
    desktopApi('/playback/jump', { method: 'POST', body: JSON.stringify({ ms: 10000 }) })
      .then(status => {
        seekLockUntil = Date.now() + 500;
        seek.value = status.position;
        elapsed.textContent = formatTime(status.time_ms / 1000);
      })
      .catch(error => showToast(error.message));
    return;
  }
  if (!mediaPlayer.src || !Number.isFinite(mediaPlayer.duration)) return;
  mediaPlayer.currentTime = Math.min(mediaPlayer.duration, mediaPlayer.currentTime + 10);
});

document.getElementById('full-video').addEventListener('click', async () => {
  if (!desktopApiAvailable && !mediaPlayer.src) {
    showToast('Load a media file first');
    return;
  }
  mediaSession.classList.add('video-expanded');
  showExpandedControls();
  try {
    if (!document.fullscreenElement) await mediaSession.requestFullscreen();
    setTimeout(showExpandedControls, 100);
    setTimeout(showExpandedControls, 300);
  } catch (error) {
    showToast('Browser fullscreen is not available');
  }
});

let controlsHideTimer;
const videoStage = document.querySelector('.video-stage');

function showExpandedControls() {
  clearTimeout(controlsHideTimer);
  mediaSession.classList.add('controls-hovered');
}

function hideExpandedControlsAfterDelay(delay = 1000) {
  clearTimeout(controlsHideTimer);
  if (!mediaSession.classList.contains('video-expanded')) return;
  controlsHideTimer = setTimeout(() => {
    mediaSession.classList.remove('controls-hovered');
  }, delay);
}

mediaSession.addEventListener('pointermove', event => {
  if (!mediaSession.classList.contains('video-expanded')) return;
  const rect = mediaSession.getBoundingClientRect();
  if (event.clientY >= rect.bottom - 140) showExpandedControls();
});

const playerPanel = mediaSession.querySelector('.player-panel');
playerPanel.addEventListener('pointerenter', () => {
  clearTimeout(controlsHideTimer);
  showExpandedControls();
});
playerPanel.addEventListener('pointermove', () => {
  clearTimeout(controlsHideTimer);
  showExpandedControls();
});
playerPanel.addEventListener('pointerleave', () => {
  clearTimeout(controlsHideTimer);
  mediaSession.classList.remove('controls-hovered');
});

mediaSession.addEventListener('pointerleave', () => hideExpandedControlsAfterDelay(800));

document.addEventListener('fullscreenchange', () => {
  if (!document.fullscreenElement) {
    mediaSession.classList.remove('video-expanded');
  } else {
    setTimeout(showExpandedControls, 50);
  }
});

document.addEventListener('keydown', event => {
  if (event.key === 'Escape') mediaSession.classList.remove('video-expanded');
});

const speedControl = document.getElementById('speed-control');
const pitchControl = document.getElementById('pitch-control');
speedControl.addEventListener('input', event => {
  mediaPlayer.playbackRate = Number(event.target.value) / 100;
  document.getElementById('tempo-value').textContent = `${event.target.value}%`;
});
pitchControl.addEventListener('input', event => {
  document.getElementById('pitch-value').textContent = `${event.target.value} semitones`;
});
document.getElementById('reset-playback').addEventListener('click', () => {
  speedControl.value = 100;
  pitchControl.value = 0;
  mediaPlayer.playbackRate = 1;
  document.getElementById('tempo-value').textContent = '100%';
  document.getElementById('pitch-value').textContent = '0 semitones';
});

seek.addEventListener('pointerdown', event => {
  isSeekDragging = true;
  seekLockUntil = Date.now() + 2500;
  try {
    seek.setPointerCapture(event.pointerId);
  } catch (error) {
    // Pointer capture may be unavailable for synthetic or older browser events.
  }
});

seek.addEventListener('pointercancel', () => {
  isSeekDragging = false;
  seekLockUntil = Date.now() + 2500;
});

seek.addEventListener('input', () => {
  isSeekDragging = true;
  seekLockUntil = Date.now() + 2500;
});

function applyDesktopSeek(event) {
  isSeekDragging = false;
  const selectedRatio = Number(event.target.value);
  const selectedSeconds = Math.round(desktopDurationSeconds * selectedRatio);
  seek.value = selectedRatio;
  elapsed.textContent = formatTime(selectedSeconds);
  seekLockUntil = Date.now() + 2500;
  seekElapsedLockUntil = Date.now() + 2500;
  if (desktopApiAvailable) {
    desktopApi('/playback/seek', {
      method: 'POST',
      body: JSON.stringify({ ratio: selectedRatio })
    }).then(status => {
      seek.value = status.position;
      if (status.playing) {
        elapsed.textContent = formatTime(status.time_ms / 1000);
      } else {
        elapsed.textContent = formatTime(selectedSeconds);
      }
      seekLockUntil = Date.now() + 1000;
    }).catch(error => showToast(error.message));
    return;
  }
  if (!Number.isFinite(mediaPlayer.duration)) return;
  mediaPlayer.currentTime = Number(event.target.value);
  elapsed.textContent = formatTime(mediaPlayer.currentTime);
}

seek.addEventListener('change', applyDesktopSeek);
seek.addEventListener('pointerup', event => {
  isSeekDragging = false;
  seekLockUntil = Date.now() + 2500;
  try {
    seek.releasePointerCapture(event.pointerId);
  } catch (error) {
    // Pointer capture may already be released after a browser-level drag end.
  }
});

document.querySelectorAll('.control-stack input[type="range"]').forEach(input => {
  input.addEventListener('input', () => {
    if (input.closest('.metric-card')) return;
  });
});

refreshDesktopStatus();
setInterval(refreshDesktopStatus, 250);

const waveform = document.getElementById('waveform');
for (let index = 0; index < 86; index += 1) {
  const bar = document.createElement('i');
  const height = 18 + Math.round(Math.abs(Math.sin(index * 1.73) * 72) + (index % 7) * 4);
  bar.style.setProperty('--h', `${Math.min(height, 96)}%`);
  waveform.appendChild(bar);
}

document.getElementById('analyze-button').addEventListener('click', event => {
  const status = document.getElementById('analysis-status');
  event.currentTarget.disabled = true;
  status.textContent = 'Analyzing';
  setTimeout(() => {
    status.textContent = 'Complete';
    event.currentTarget.disabled = false;
    showToast('Audio analysis complete');
  }, 900);
});

document.querySelectorAll('.option-card').forEach(card => card.addEventListener('click', () => {
  document.querySelectorAll('.option-card').forEach(item => item.classList.remove('active'));
  card.classList.add('active');
}));

document.querySelectorAll('.segmented button').forEach(button => button.addEventListener('click', () => {
  document.querySelectorAll('.segmented button').forEach(item => item.classList.remove('active'));
  button.classList.add('active');
}));

document.getElementById('start-export').addEventListener('click', event => {
  const progress = document.getElementById('export-progress');
  const status = document.getElementById('export-status');
  event.currentTarget.disabled = true;
  let value = 0;
  status.textContent = 'Rendering 0%';
  const timer = setInterval(() => {
    value += 10;
    progress.style.width = `${value}%`;
    status.textContent = `Rendering ${value}%`;
    if (value >= 100) {
      clearInterval(timer);
      status.textContent = 'Export complete';
      event.currentTarget.disabled = false;
      showToast('Demo export complete');
    }
  }, 180);
});
