import time

import pico2d

from game_config import asset_path


_SOUND_CONFIG = {
    "laser": ("LaserSound.wav", 40, 0.12),
    "axe": ("Shoot.WAV", 62, 0.1),
    "player_hit": ("PlayerHitSound.ogg", 70, 0.45),
    "player_dead": ("PlayerDeadSound.mp3", 78, 0.0),
    "experience_gem": ("ExperienceGemSound.wav", 58, 0.08),
    "level_up": ("PlayerLevelUp.mp3", 72, 0.15),
}
_sounds = {}
_last_played = {}
_title_music = None
_game_music = None
_game_music_playing = False
_pico2d_runtime = pico2d.open_canvas.__globals__


def _audio_is_available():
    return bool(_pico2d_runtime.get("audio_on", getattr(pico2d, "audio_on", True)))


def play_sound(sound_id):
    config = _SOUND_CONFIG.get(sound_id)
    if config is None or not _audio_is_available():
        return False

    filename, volume, minimum_interval = config
    now = time.monotonic()
    if now - _last_played.get(sound_id, 0.0) < minimum_interval:
        return False

    if sound_id not in _sounds:
        try:
            sound = pico2d.load_wav(asset_path(filename))
            sound.set_volume(volume)
        except (OSError, RuntimeError):
            _sounds[sound_id] = None
            return False
        _sounds[sound_id] = sound

    sound = _sounds[sound_id]
    if sound is None:
        return False

    sound.play()
    _last_played[sound_id] = now
    return True


def start_title_music():
    global _title_music

    if not _audio_is_available():
        return False
    if _title_music is None:
        try:
            _title_music = pico2d.load_music(asset_path("TitleBackgroundMusic.mp3"))
            _title_music.set_volume(42)
        except (OSError, RuntimeError):
            _title_music = False
            return False
    if _title_music is False:
        return False

    _title_music.repeat_play()
    return True


def stop_title_music():
    if _title_music not in (None, False):
        _title_music.stop()


def start_game_music():
    global _game_music, _game_music_playing

    if not _audio_is_available():
        return False
    if _game_music is None:
        try:
            _game_music = pico2d.load_music(asset_path("InGameBGM.wav"))
            _game_music.set_volume(32)
        except (OSError, RuntimeError):
            _game_music = False
            return False
    if _game_music is False:
        return False
    if not _game_music_playing:
        _game_music.repeat_play()
        _game_music_playing = True
    return True


def stop_game_music():
    global _game_music_playing

    if _game_music not in (None, False) and _game_music_playing:
        _game_music.stop()
    _game_music_playing = False