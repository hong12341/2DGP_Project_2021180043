import math
import random

from pico2d import SDLK_1, SDLK_2, SDLK_3, SDLK_DOWN, SDLK_ESCAPE, SDLK_RETURN, SDLK_SPACE, SDLK_UP, SDLK_v
from pico2d import SDLK_a, SDLK_c, SDLK_d
from pico2d import SDL_KEYDOWN, SDL_KEYUP, SDLK_s, SDLK_w
from pico2d import clear_canvas, draw_circle, draw_line, draw_rectangle, load_image

import camera
import audio_manager
from boss import BloodProjectile, ExperienceVacuumItem, RecoveryItem, SlimeKing, SupplyChest, VampireBoss, WorldTreeBoss, BossBatProjectile, WorldRootProjectile
import game_framework
import pixel_ui

import title_state
from game_config import SCREEN_HEIGHT, SCREEN_WIDTH, WORLD_HEIGHT, WORLD_WIDTH, asset_path
from experience import ExperienceOrb
from player import Player
from slime import Bat, Golem, Slime
from weapon import AxeProjectile, BombProjectile, CompanionBullet, LaserBeam, draw_shuriken


MAX_SLIMES = 220
WORLD_TREE_SUMMON_COUNT = 18
SPAWN_INTERVAL = 0.22
SPAWN_START_INTERVAL = 0.82
SPAWN_RAMP_SECONDS = 90.0
SLIME_SEPARATION_RADIUS = 56.0
SLIME_MIN_DISTANCE = 38.0
NIGHT_SECONDS = 32
DAY_SECONDS = 32
MAX_ABILITY_LEVEL = 5
MAX_REVIVE_LEVEL = 1
LASER_BASE_RANGE = 420
LASER_RANGE_PER_LEVEL = 55
DRAIN_BREAK_RANGE_MULTIPLIER = 1.75
ICE_BURST_DURATION = 0.18
ICE_BURST_GAP = 1.2
ICE_FREEZE_DURATION = 0.55
HEALTH_REGEN_PER_SECOND = 0.005
BOSS_LEVEL_REQUIREMENTS = (10, 25, 40)
BOSS_JUMP_DAMAGE = 25
BOSS_JUMP_RADIUS = 105
BOSS_PULSE_DAMAGE = 12
BOSS_PULSE_RADIUS = 220
CHEST_COUNT = 8
WORLD_TREE_POISON_CENTER_SECONDS = 90.0
WORLD_TREE_POISON_MAX_MARGIN = WORLD_WIDTH / 2 - 120

_player = None
_camera = None
_slimes = []
_projectiles = []
_laser_beams = []
_experience_orbs = []
_skill_rings = []
_pressed_keys = set()
_elapsed = 0.0
_spawn_timer = 0.0
_attack_timer = 0.0
_damage_timer = 0.0
_root_snare_remaining = 0.0
_game_over = False
_game_over_choice = 0
_game_clear = False
_level_up_pending = 0
_upgrade_choices = []
_upgrade_history = []
_bomb_timer = 0.0
_shockwave_timer = 0.0
_lightning_timer = 0.0
_lightning_arcs = []
_ice_damage_cooldowns = {}
_companion_timers = []
_ice_burst_timer = 0.0
_shuriken_cooldowns = {}
_shuriken_image = None
_skill_icons = {}
_floor_details = []
_boss = None
_boss_clone = None
_boss_spawned = False
_stage = 1
_recovery_items = []
_chests = []
_root_bursts = []
_world_poison_margin = 0.0
_invincible = False
_revive_used = False

_UPGRADE_INFO = {
    "laser": ("레이저", "기본공격이 레이저광선으로 변경 (관통)"),
    "chain_lightning": ("연쇄 번개", "번개가 가까운 적에게 연속 전이"),
    "ice": ("빙결", "주변 적 빙결 및 주기 피해"),
    "shockwave": ("충격파", "강한 주기적 범위 피해"),
    "max_health": ("최대 체력", "최대 체력 20 증가"),
    "bomb": ("폭탄", "화면 속 무작위 적에게 투척"),
    "shuriken": ("수리검", "주위를 돌며 공격"),
    "magnet": ("자석", "경험치 획득 범위 증가"),
    "attack_power": ("공격력", "모든 공격 피해 증가"),
    "axe_upgrade": ("도끼 강화", "도끼 수·피해와 주변 적 피해 강화"),
    "experience_gain": ("경험치 획득량", "획득 경험치 20% 증가"),
    "cooldown_reduction": ("재사용 감소", "주기형 기술 대기시간 감소"),
    "attack_speed": ("공격 속도", "기본 공격 간격 감소"),
    "move_speed": ("이동 속도", "이동 속도 12% 증가"),
    "attack_range": ("공격 범위", "모든 무기 크기와 사거리 증가"),
    "revive": ("부활의 서", "쓰러지면 중앙에서 한 번 부활"),
    "companion": ("동료", "따라다니며 총으로 적 공격"),
    "curse": ("저주", "보스 외 적 이동 속도 감소"),
    "vampirism": ("흡혈", "적 처치 시 체력 회복"),
}
_UPGRADE_IDS = tuple(_UPGRADE_INFO)


def enter():
    global _player, _camera, _slimes, _projectiles, _laser_beams, _experience_orbs
    global _skill_rings, _pressed_keys
    global _elapsed, _spawn_timer
    global _attack_timer, _damage_timer, _root_snare_remaining, _game_over, _game_over_choice, _game_clear
    global _level_up_pending, _upgrade_choices, _upgrade_history, _bomb_timer, _shockwave_timer, _ice_burst_timer
    global _lightning_timer, _lightning_arcs
    global _ice_damage_cooldowns
    global _companion_timers
    global _shuriken_cooldowns, _shuriken_image
    global _floor_details, _boss, _boss_clone, _boss_spawned, _recovery_items, _chests, _stage
    global _root_bursts, _world_poison_margin
    global _invincible
    global _revive_used

    random.seed(17)
    _player = Player()
    _camera = camera.Camera()
    _camera.follow(_player.x, _player.y)
    _slimes = [
        Slime("slime_green.png", 1350, 1750, speed=58),
        Slime("slime_green.png", 1880, 1510, speed=66),
        Slime("slime_red.png", 1910, 1800, speed=80, health=4),
        Slime("slime_green.png", 1450, 1370, speed=62),
        Slime("slime_green.png", 1810, 1940, speed=68),
    ]
    _projectiles = []
    _laser_beams = []
    _experience_orbs = []
    _skill_rings = []
    _pressed_keys = set()
    _elapsed = 0.0
    _spawn_timer = 0.0
    _attack_timer = 0.0
    _damage_timer = 0.0
    _root_snare_remaining = 0.0
    _game_over = False
    _game_over_choice = 0
    _game_clear = False
    _invincible = False
    _revive_used = False
    _level_up_pending = 0
    _upgrade_choices = []
    _upgrade_history = []
    _bomb_timer = 0.0
    _shockwave_timer = 0.0
    _lightning_timer = 0.0
    _lightning_arcs = []
    _ice_damage_cooldowns = {}
    _companion_timers = []
    _ice_burst_timer = 0.0
    _shuriken_cooldowns = {}
    _shuriken_image = None
    _boss = None
    _boss_clone = None
    _boss_spawned = False
    _stage = 1
    _world_poison_margin = 0.0
    _root_bursts = []
    _recovery_items = []
    _chests = [
        SupplyChest(
            random.randint(100, WORLD_WIDTH - 100),
            random.randint(100, WORLD_HEIGHT - 100),
        )
        for _ in range(CHEST_COUNT)
    ]
    _floor_details = [
        (random.randint(30, WORLD_WIDTH - 30), random.randint(30, WORLD_HEIGHT - 30),
         random.randint(12, 38), random.randint(5, 17), random.choice((0, 1)))
        for _ in range(520)
    ]
    audio_manager.start_game_music()


def exit():
    global _player, _camera, _slimes, _projectiles, _laser_beams, _experience_orbs
    global _skill_rings, _pressed_keys
    global _boss, _recovery_items, _chests
    audio_manager.stop_game_music()
    _player = None
    _camera = None
    _slimes = []
    _projectiles = []
    _laser_beams = []
    _experience_orbs = []
    _skill_rings = []
    _boss = None
    _recovery_items = []
    _chests = []
    _pressed_keys = set()


def handle_events(event):
    global _game_over, _game_over_choice, _invincible, _level_up_pending

    if event.type == SDL_KEYDOWN:
        was_pressed = event.key in _pressed_keys
        _pressed_keys.add(event.key)
        if _game_clear:
            if event.key in (SDLK_RETURN, SDLK_SPACE, SDLK_ESCAPE):
                game_framework.change_state(title_state)
            return
        if _game_over:
            if event.key in (SDLK_UP, SDLK_w):
                _game_over_choice = 0
            elif event.key in (SDLK_DOWN, SDLK_s):
                _game_over_choice = 1
            elif event.key == SDLK_1:
                _resume_game()
            elif event.key == SDLK_2:
                game_framework.change_state(title_state)
            elif event.key in (SDLK_RETURN, SDLK_SPACE):
                if _game_over_choice == 0:
                    _resume_game()
                else:
                    game_framework.change_state(title_state)
            elif event.key == SDLK_ESCAPE:
                game_framework.change_state(title_state)
            return

        if event.key == SDLK_v and not was_pressed:
            _invincible = not _invincible
        elif event.key == SDLK_c and not was_pressed and not _game_over:
            _player.level += 1
            _level_up_pending += 1
            if not _upgrade_choices:
                _roll_upgrade_choices()
        elif event.key == SDLK_ESCAPE:
            game_framework.change_state(title_state)
        elif _level_up_pending:
            if event.key in (SDLK_1, SDLK_2, SDLK_3):
                _select_upgrade(event.key - SDLK_1)
    elif event.type == SDL_KEYUP:
        _pressed_keys.discard(event.key)


def _resume_game():
    global _game_over, _damage_timer

    _player.health = _player.max_health
    _damage_timer = 2.0
    _game_over = False


def update(delta_time):
    global _elapsed, _spawn_timer, _attack_timer, _damage_timer
    global _game_over, _game_clear, _root_snare_remaining

    if _game_clear:
        return

    if _game_over or _level_up_pending:
        return

    _elapsed += delta_time
    if _boss is None:
        _spawn_timer += delta_time
    _attack_timer += delta_time
    _damage_timer = max(0.0, _damage_timer - delta_time)
    _root_snare_remaining = max(0.0, _root_snare_remaining - delta_time)
    _player.update(delta_time, set() if _root_snare_remaining > 0 else _pressed_keys)
    _regenerate_player_health(delta_time)
    _camera.follow(_player.x, _player.y)

    if not _boss_spawned and ((_stage == 1 and _player.level >= BOSS_LEVEL_REQUIREMENTS[0]) or
                              (_stage == 2 and _player.level >= BOSS_LEVEL_REQUIREMENTS[1]) or
                              (_stage == 3 and _player.level >= BOSS_LEVEL_REQUIREMENTS[2])):
        _spawn_boss()
    _update_boss(delta_time)
    _update_world_tree_patterns(delta_time)
    for chest in _chests:
        chest.update(delta_time)

    is_night = _elapsed % (NIGHT_SECONDS + DAY_SECONDS) >= DAY_SECONDS
    speed_multiplier = 1.35 if is_night else 1.0
    ice_level = _player.ability_levels["ice"]
    ice_radius = int(round((80 + ice_level * 32) * 1.5 * _weapon_range_multiplier()))
    ice_pulse_active = ice_level > 0 and _ice_burst_timer < ICE_BURST_DURATION
    curse_level = _player.ability_levels["curse"]
    curse_multiplier = max(0.35, 1.0 - curse_level * 0.1)
    slime_buckets = _build_slime_buckets(SLIME_SEPARATION_RADIUS)
    for slime_index, slime in enumerate(_slimes):
        slime.freeze_remaining = max(0.0, getattr(slime, "freeze_remaining", 0.0) - delta_time)
        dx = _player.x - slime.x
        dy = _player.y - slime.y
        if ice_pulse_active and dx * dx + dy * dy <= ice_radius * ice_radius:
            slime.freeze_remaining = max(slime.freeze_remaining, ICE_FREEZE_DURATION)
        separation_x, separation_y = _slime_separation(slime_index, slime, slime_buckets)
        if slime.freeze_remaining <= 0:
            slime.update(
                delta_time,
                _player.x,
                _player.y,
                speed_multiplier * curse_multiplier,
                separation_x,
                separation_y,
            )
        distance = ((_player.x - slime.x) ** 2 + (_player.y - slime.y) ** 2) ** 0.5
        if distance < 43 and _damage_timer <= 0:
            _damage_player(10)

    _resolve_slime_overlaps()

    _update_projectiles(delta_time)
    _update_ability_effects(delta_time)
    _update_experience_orbs(delta_time)
    _update_recovery_items(delta_time)
    if _level_up_pending or _game_over:
        return

    if _boss is None:
        spawn_interval = _current_spawn_interval()
        spawn_cap = MAX_SLIMES
        if len(_slimes) >= spawn_cap:
            _spawn_timer = min(_spawn_timer, spawn_interval)
        elif _spawn_timer >= spawn_interval:
            _spawn_timer -= spawn_interval
            batch_count = _spawn_batch_count(_elapsed, _stage)
            for _ in range(batch_count):
                if len(_slimes) >= spawn_cap:
                    break
                _spawn_slime(is_night)

    laser_level = _player.ability_levels["laser"]
    attack_range = (
        _laser_range(laser_level)
        if laser_level
        else _effective_attack_range()
    )
    targets = [
        slime for slime in _slimes
        if (slime.x - _player.x) ** 2 + (slime.y - _player.y) ** 2 <= attack_range ** 2
    ]
    targets.extend(
        chest for chest in _chests
        if (chest.x - _player.x) ** 2 + (chest.y - _player.y) ** 2 <= attack_range ** 2
    )
    for boss_actor in (_boss, _boss_clone):
        if (boss_actor is not None
                and (boss_actor.x - _player.x) ** 2 + (boss_actor.y - _player.y) ** 2 <= attack_range ** 2):
            targets.append(boss_actor)
    attack_speed_level = _player.ability_levels["attack_speed"]
    attack_speed_multiplier = max(0.5, 1.0 - attack_speed_level * 0.1)
    attack_interval = _player.attack_interval * attack_speed_multiplier
    if _attack_timer >= attack_interval and targets:
        _attack_timer = 0.0
        target_count = laser_level if laser_level else 1 + _player.ability_levels["axe_upgrade"]
        volley_targets = sorted(
            targets,
            key=lambda slime: (slime.x - _player.x) ** 2 + (slime.y - _player.y) ** 2,
        )[:target_count]
        if laser_level:
            _fire_laser(volley_targets, laser_level)
        else:
            _fire_axes(volley_targets)


def _update_projectiles(delta_time):
    global _root_snare_remaining

    surviving_projectiles = []
    for projectile in _projectiles:
        if isinstance(projectile, (BossBatProjectile, BloodProjectile, WorldRootProjectile)):
            still_active = projectile.update(delta_time)
            if still_active:
                player_dx = _player.x - projectile.x
                player_dy = _player.y - projectile.y
                if player_dx * player_dx + player_dy * player_dy < 42 ** 2:
                    can_snare = not _invincible and _damage_timer <= 0 and not _game_over
                    _damage_player(getattr(projectile, "damage", projectile.DAMAGE))
                    if isinstance(projectile, WorldRootProjectile) and can_snare:
                        _root_snare_remaining = max(_root_snare_remaining, projectile.snare_duration)
                    still_active = False
            if still_active:
                surviving_projectiles.append(projectile)
            continue
        if isinstance(projectile, BombProjectile):
            bomb_targets = list(_slimes)
            bomb_targets.extend(boss for boss in (_boss, _boss_clone) if boss is not None)
            still_active = projectile.update(delta_time, bomb_targets)
        else:
            still_active = projectile.update(delta_time)
        if not still_active:
            if isinstance(projectile, BombProjectile) and projectile.exploded:
                _explode_bomb(projectile)
            continue

        if isinstance(projectile, BombProjectile):
            surviving_projectiles.append(projectile)
            continue

        hit_enemy = next(
            (
                enemy for enemy in _active_enemies()
                if (enemy.x - projectile.x) ** 2 + (enemy.y - projectile.y) ** 2 < _enemy_hit_radius(enemy) ** 2
            ),
            None,
        )
        if hit_enemy is None:
            surviving_projectiles.append(projectile)
            continue

        _damage_enemy(hit_enemy, _scaled_damage(projectile.damage))
        if isinstance(projectile, AxeProjectile):
            axe_level = _player.ability_levels["axe_upgrade"]
            if axe_level:
                splash_radius = (48 + axe_level * 12) * _weapon_range_multiplier()
                splash_damage = _scaled_damage(projectile.damage * (0.25 + axe_level * 0.1))
                for enemy in list(_active_enemies()):
                    if enemy is hit_enemy or isinstance(enemy, SupplyChest):
                        continue
                    dx = enemy.x - hit_enemy.x
                    dy = enemy.y - hit_enemy.y
                    if dx * dx + dy * dy <= (splash_radius + _enemy_hit_radius(enemy)) ** 2:
                        _damage_enemy(enemy, splash_damage)

    _projectiles[:] = surviving_projectiles


def _regenerate_player_health(delta_time):
    regen_amount = _player.max_health * HEALTH_REGEN_PER_SECOND * delta_time
    _player.health = min(_player.max_health, _player.health + regen_amount)


def _damage_player(amount):
    global _damage_timer, _game_over, _revive_used

    if _invincible or _damage_timer > 0 or _game_over:
        return
    _player.health = max(0, _player.health - amount)
    _damage_timer = 0.55
    if _player.health == 0:
        if _player.ability_levels["revive"] and not _revive_used:
            audio_manager.play_sound("player_hit")
            _revive_used = True
            _player.x = WORLD_WIDTH / 2
            _player.y = WORLD_HEIGHT / 2
            _player.health = max(1, _player.max_health // 2)
            _damage_timer = 2.0
            _camera.follow(_player.x, _player.y)
        else:
            _game_over = True
            audio_manager.play_sound("player_dead")
    else:
        audio_manager.play_sound("player_hit")


def _active_enemies():
    enemies = list(_slimes)
    if _boss is not None:
        enemies.append(_boss)
    if _boss_clone is not None:
        enemies.append(_boss_clone)
    enemies.extend(_chests)
    return enemies


def _enemy_hit_radius(enemy):
    if enemy is _boss or enemy is _boss_clone:
        return 72
    if isinstance(enemy, SupplyChest):
        return enemy.HIT_RADIUS
    return getattr(enemy, "draw_size", 64) / 2


def _spawn_boss():
    global _boss, _boss_clone, _boss_spawned

    _boss_spawned = True
    _boss_clone = None
    if _stage == 1:
        angle = random.random() * math.tau
        spawn_distance = 420
        spawn_x = max(120, min(WORLD_WIDTH - 120, _player.x + math.cos(angle) * spawn_distance))
        spawn_y = max(120, min(WORLD_HEIGHT - 120, _player.y + math.sin(angle) * spawn_distance))
        _boss = SlimeKing(spawn_x, spawn_y)
    elif _stage == 2:
        spawn_x = random.randint(120, WORLD_WIDTH - 120)
        spawn_y = random.randint(120, WORLD_HEIGHT - 120)
        _boss = VampireBoss(spawn_x, spawn_y)
    else:
        _boss = WorldTreeBoss(WORLD_WIDTH / 2, WORLD_HEIGHT / 2)


def _split_vampire_if_needed():
    global _boss_clone

    if (not isinstance(_boss, VampireBoss) or _boss_clone is not None
            or _boss.split_triggered or _boss.health > _boss.MAX_HEALTH * 0.5):
        return

    _boss.split_triggered = True
    clone_x = _boss.x + 280
    if clone_x > WORLD_WIDTH - 120:
        clone_x = _boss.x - 280
    _boss_clone = VampireBoss(clone_x, _boss.y)
    _boss_clone.health = max(_boss.health, _boss.MAX_HEALTH * 0.5)
    _boss_clone.animation_time = _boss.animation_time
    _boss_clone.pattern_timer = _boss.pattern_timer
    _boss_clone.pattern_index = _boss.pattern_index
    _boss_clone.drain_timer = _boss.drain_timer + VampireBoss.DRAIN_INTERVAL * 0.5
    _boss_clone.bat_sweep_index = _boss.bat_sweep_index + 1
    _boss_clone.split_triggered = True


def _update_boss(delta_time):
    global _world_poison_margin

    if _boss is None:
        return

    _split_vampire_if_needed()

    bosses = [_boss]
    if _boss_clone is not None:
        bosses.append(_boss_clone)
    for boss_actor in bosses:
        _update_boss_actor(boss_actor, delta_time)


def _update_boss_actor(boss_actor, delta_time):
    global _world_poison_margin

    for event, event_x, event_y in boss_actor.update(delta_time, _player.x, _player.y):
        if event == "jump_start":
            _skill_rings.append({
                "x": event_x,
                "y": event_y,
                "radius": BOSS_JUMP_RADIUS,
                "remaining": _boss.JUMP_TELEGRAPH,
                "duration": _boss.JUMP_TELEGRAPH,
                "color": (255, 108, 104),
            })
        elif event == "jump_land":
            _damage_boss_landing(event_x, event_y)
        elif event == "pulse":
            _damage_boss_pulse(event_x, event_y)
        elif event in ("bat_swarm", "blood_barrage"):
            _apply_boss_pattern(event, event_x, event_y, boss_actor)
        elif event == "root_bind":
            _spawn_world_root_bind(boss_actor)
        elif event == "blood_drain":
            drain_distance = math.hypot(_player.x - boss_actor.x, _player.y - boss_actor.y)
            if drain_distance <= _effective_attack_range():
                boss_actor.drain_remaining = 3.0
                boss_actor.drain_tick = 0.0
        elif event == "root_burst":
            _root_bursts.append({
                "x": event_x,
                "y": event_y,
                "radius": 125,
                "remaining": 0.9,
                "duration": 0.9,
                "damage": 22,
                "color": (127, 190, 91),
                "triggered": False,
            })
        elif event == "thorn_strike":
            _root_bursts.append({
                "x": event_x,
                "y": event_y,
                "radius": 100,
                "remaining": 0.75,
                "duration": 0.75,
                "damage": 32 if boss_actor.phase_two else 26,
                "color": (238, 112, 82),
                "triggered": False,
            })
        elif event == "root_barrage":
            dx = event_x - boss_actor.x
            dy = event_y - boss_actor.y
            length = math.hypot(dx, dy) or 1
            perpendicular_x = -dy / length
            perpendicular_y = dx / length
            safe_index = boss_actor.pattern_index % 7
            for index in range(7):
                if index == safe_index:
                    continue
                offset = (index - 3) * 150
                _root_bursts.append({
                    "x": event_x + perpendicular_x * offset,
                    "y": event_y + perpendicular_y * offset,
                    "radius": 78,
                    "remaining": 0.85,
                    "duration": 0.85,
                    "damage": 22,
                    "color": (127, 190, 91),
                    "triggered": False,
                })
        elif event == "world_tree_awaken":
            _skill_rings.append({
                "x": event_x,
                "y": event_y,
                "radius": 320,
                "remaining": 1.0,
                "duration": 1.0,
                "color": (126, 223, 101),
            })
        elif event == "world_summon":
            _summon_world_minions(event_x, event_y)
            _skill_rings.append({
                "x": event_x,
                "y": event_y,
                "radius": 150,
                "remaining": 0.8,
                "duration": 0.8,
                "color": (125, 208, 98),
            })

    if isinstance(boss_actor, VampireBoss) and boss_actor.drain_remaining > 0:
        drain_distance = math.hypot(_player.x - boss_actor.x, _player.y - boss_actor.y)
        if drain_distance > _effective_attack_range() * DRAIN_BREAK_RANGE_MULTIPLIER:
            boss_actor.drain_remaining = 0.0
            boss_actor.drain_tick = 0.0
        else:
            boss_actor.drain_remaining = max(0.0, boss_actor.drain_remaining - delta_time)
            boss_actor.drain_tick -= delta_time
            if boss_actor.drain_tick <= 0:
                boss_actor.drain_tick = 0.5
                _damage_player(5)
                boss_actor.health = min(boss_actor.MAX_HEALTH, boss_actor.health + 8)

    distance = math.hypot(_player.x - boss_actor.x, _player.y - boss_actor.y)
    if distance < 108 and not getattr(boss_actor, "is_jumping", False):
        if isinstance(boss_actor, WorldTreeBoss):
            _damage_player(15 if boss_actor.phase_two else 12)
        elif isinstance(boss_actor, VampireBoss):
            _damage_player(14)
        else:
            _damage_player(16)


def _damage_boss_landing(x, y):
    if (_player.x - x) ** 2 + (_player.y - y) ** 2 <= BOSS_JUMP_RADIUS ** 2:
        _damage_player(BOSS_JUMP_DAMAGE)
    _skill_rings.append({
        "x": x,
        "y": y,
        "radius": BOSS_JUMP_RADIUS,
        "remaining": 0.45,
        "duration": 0.45,
        "color": (255, 135, 88),
    })


def _damage_boss_pulse(x, y):
    if (_player.x - x) ** 2 + (_player.y - y) ** 2 <= BOSS_PULSE_RADIUS ** 2:
        _damage_player(BOSS_PULSE_DAMAGE)
    _skill_rings.append({
        "x": x,
        "y": y,
        "radius": BOSS_PULSE_RADIUS,
        "remaining": 0.55,
        "duration": 0.55,
        "color": (174, 87, 190),
    })


def _current_spawn_interval():
    progress = min(1.0, _elapsed / SPAWN_RAMP_SECONDS)
    return SPAWN_START_INTERVAL - (SPAWN_START_INTERVAL - SPAWN_INTERVAL) * progress


def _spawn_batch_count(elapsed, stage):
    if elapsed >= 60:
        time_batch = 3
    elif elapsed >= 30:
        time_batch = 2
    else:
        time_batch = 1
    stage_bonus = 0 if stage <= 1 else stage
    return time_batch + stage_bonus


def _build_slime_buckets(cell_size):
    buckets = {}
    for index, slime in enumerate(_slimes):
        cell = (int(slime.x // cell_size), int(slime.y // cell_size))
        buckets.setdefault(cell, []).append((index, slime))
    return buckets


def _slime_separation(slime_index, slime, buckets=None):
    separation_x = 0.0
    separation_y = 0.0
    slime_count = len(_slimes)
    radius_squared = SLIME_SEPARATION_RADIUS ** 2

    if buckets is None:
        candidates = enumerate(_slimes)
    else:
        cell_x = int(slime.x // SLIME_SEPARATION_RADIUS)
        cell_y = int(slime.y // SLIME_SEPARATION_RADIUS)
        candidates = (
            pair
            for offset_x in (-1, 0, 1)
            for offset_y in (-1, 0, 1)
            for pair in buckets.get((cell_x + offset_x, cell_y + offset_y), ())
        )

    for other_index, other in candidates:
        if other is slime:
            continue

        dx = slime.x - other.x
        dy = slime.y - other.y
        distance_squared = dx * dx + dy * dy
        if distance_squared >= radius_squared:
            continue

        if distance_squared <= 1:
            first_index = min(slime_index, other_index)
            second_index = max(slime_index, other_index)
            angle = (first_index * max(1, slime_count) + second_index + 1) * 2.399963
            direction = 1 if slime_index == first_index else -1
            separation_x += math.cos(angle) * direction
            separation_y += math.sin(angle) * direction
            continue

        distance = math.sqrt(distance_squared)
        strength = (SLIME_SEPARATION_RADIUS - distance) / SLIME_SEPARATION_RADIUS
        separation_x += dx / distance * strength
        separation_y += dy / distance * strength

    return separation_x, separation_y


def _resolve_slime_overlaps():
    minimum_distance_squared = SLIME_MIN_DISTANCE ** 2
    for _ in range(3):
        for first_index, first in enumerate(_slimes):
            for second_index in range(first_index + 1, len(_slimes)):
                second = _slimes[second_index]
                dx = second.x - first.x
                dy = second.y - first.y
                if abs(dx) >= SLIME_MIN_DISTANCE or abs(dy) >= SLIME_MIN_DISTANCE:
                    continue
                distance_squared = dx * dx + dy * dy
                if distance_squared >= minimum_distance_squared:
                    continue

                if distance_squared <= 1:
                    angle = (first_index * len(_slimes) + second_index + 1) * 2.399963
                    direction_x = math.cos(angle)
                    direction_y = math.sin(angle)
                    distance = 0.0
                else:
                    distance = math.sqrt(distance_squared)
                    direction_x = dx / distance
                    direction_y = dy / distance

                correction = (SLIME_MIN_DISTANCE - distance) / 2
                first.x -= direction_x * correction
                first.y -= direction_y * correction
                second.x += direction_x * correction
                second.y += direction_y * correction


def _damage_slime(slime, damage):
    if slime not in _slimes:
        return
    slime.health -= damage
    if slime.health <= 0:
        _slimes.remove(slime)
        _experience_orbs.append(ExperienceOrb(slime.x, slime.y))
        _heal_from_kill()


def _damage_enemy(enemy, damage):
    if enemy is _boss or enemy is _boss_clone:
        enemy.health -= damage
        if enemy is _boss:
            _split_vampire_if_needed()
        if enemy.health <= 0:
            _defeat_boss(enemy)
            _heal_from_kill()
    elif isinstance(enemy, SupplyChest):
        _damage_chest(enemy, damage)
    else:
        _damage_slime(enemy, damage)


def _damage_chest(chest, damage):
    if chest not in _chests:
        return
    chest.health -= damage
    if chest.health > 0:
        return

    _chests.remove(chest)
    if random.random() < 0.5:
        _recovery_items.append(RecoveryItem(chest.x, chest.y))
    else:
        _recovery_items.append(ExperienceVacuumItem(chest.x, chest.y))
    _heal_from_kill()
    _skill_rings.append({
        "x": chest.x,
        "y": chest.y,
        "radius": 42,
        "remaining": 0.3,
        "duration": 0.3,
        "color": (255, 215, 104),
    })


def _heal_from_kill():
    level = _player.ability_levels["vampirism"]
    if level:
        heal_amount = _player.max_health * 0.001 * level
        _player.health = min(_player.max_health, _player.health + heal_amount)


def _defeat_boss(defeated_boss):
    global _boss, _boss_clone, _stage, _boss_spawned, _game_clear
    global _slimes, _spawn_timer, _projectiles, _laser_beams

    if defeated_boss is _boss_clone:
        _boss_clone = None
    elif defeated_boss is _boss:
        _boss = _boss_clone
        _boss_clone = None
    if _boss is not None or _boss_clone is not None:
        return
    drop_x = defeated_boss.x
    drop_y = defeated_boss.y
    _recovery_items.append(RecoveryItem(drop_x, drop_y))
    experience_to_two_levels = max(0, _player.level * 5 - _player.experience)
    experience_to_two_levels += (_player.level + 1) * 5
    experience_for_half_level = (_player.level + 2) * 5 * 0.5
    experience_multiplier = 1.0 + _player.ability_levels["experience_gain"] * 0.2
    _grant_experience(
        (experience_to_two_levels + experience_for_half_level) / experience_multiplier
    )
    _skill_rings.append({
        "x": drop_x,
        "y": drop_y,
        "radius": 150,
        "remaining": 0.8,
        "duration": 0.8,
        "color": (255, 216, 92),
    })
    if _stage < 3:
        _stage += 1
        _boss_spawned = False
        _slimes = []
        _projectiles = []
        _laser_beams = []
        _spawn_timer = 0.0
    else:
        _game_clear = True
        _slimes = []
        _projectiles = []
        _laser_beams = []

def _scaled_damage(base_damage):
    power_level = _player.ability_levels["attack_power"]
    return base_damage * (1 + power_level * 0.2)


def _laser_range(level):
    base_range = (LASER_BASE_RANGE + level * LASER_RANGE_PER_LEVEL) * 2 / 3
    return int(base_range * _weapon_range_multiplier())


def _weapon_range_multiplier():
    range_level = _player.ability_levels["attack_range"]
    return 1.0 + range_level * 0.12


def _effective_attack_range():
    return _player.attack_range * _weapon_range_multiplier()


def _fire_laser(targets, level):
    audio_manager.play_sound("laser")
    beam_length = _laser_range(level)
    beam_width = 26 * _weapon_range_multiplier()
    hit_width = 32 * _weapon_range_multiplier()
    damaged_slimes = set()
    for target in targets[:level]:
        dx = target.x - _player.x
        dy = target.y - _player.y
        distance = math.hypot(dx, dy) or 1
        direction_x = dx / distance
        direction_y = dy / distance
        _laser_beams.append(
            LaserBeam(_player.x, _player.y, direction_x, direction_y, beam_length, beam_width)
        )

        for enemy in list(_active_enemies()):
            enemy_x = enemy.x - _player.x
            enemy_y = enemy.y - _player.y
            along_beam = enemy_x * direction_x + enemy_y * direction_y
            across_beam = abs(enemy_x * direction_y - enemy_y * direction_x)
            if enemy not in damaged_slimes and 0 <= along_beam <= beam_length and across_beam <= hit_width:
                damage = _scaled_damage(2.0 + (level - 1) * 1.15)
                _damage_enemy(enemy, damage)
                damaged_slimes.add(enemy)


def _fire_axes(targets):
    audio_manager.play_sound("axe")
    axe_level = _player.ability_levels["axe_upgrade"]
    damage = _player.axe_damage * (1 + axe_level * 0.2)
    for target in targets:
        _projectiles.append(
            AxeProjectile(
                _player.x,
                _player.y,
                target.x,
                target.y,
                damage=damage,
                speed=_player.axe_speed,
                max_distance=_player.axe_range * _weapon_range_multiplier(),
                image_size=56 * _weapon_range_multiplier(),
            )
        )


def _explode_bomb(bomb):
    radius_squared = bomb.blast_radius * bomb.blast_radius
    for enemy in list(_active_enemies()):
        dx = enemy.x - bomb.x
        dy = enemy.y - bomb.y
        if dx * dx + dy * dy <= radius_squared:
            _damage_enemy(enemy, _scaled_damage(bomb.damage))
    _skill_rings.append({
        "x": bomb.x,
        "y": bomb.y,
        "radius": bomb.blast_radius,
        "remaining": 0.38,
        "duration": 0.38,
        "color": (255, 166, 70),
    })


def _fire_bombs(level):
    visible_targets = [
        slime for slime in _slimes
        if 0 <= slime.x - _camera.x <= SCREEN_WIDTH
        and 0 <= slime.y - _camera.y <= SCREEN_HEIGHT
    ]
    for boss_actor in (_boss, _boss_clone):
        if (boss_actor is not None
                and math.hypot(boss_actor.x - _player.x, boss_actor.y - _player.y)
                <= _effective_attack_range()):
            visible_targets.append(boss_actor)
    if not visible_targets:
        return

    targets = random.sample(visible_targets, min(level, len(visible_targets)))
    for target in targets:
        drop_x = target.x + random.randint(-72, 72)
        drop_y = min(WORLD_HEIGHT - 1, target.y + random.randint(190, 300))
        _projectiles.append(
            BombProjectile(
                drop_x,
                drop_y,
                target.x,
                target.y,
                damage=2.0 + level * 1.25,
                blast_radius=(45 + level * 13) * _weapon_range_multiplier(),
                target=target,
                image_size=38 * _weapon_range_multiplier(),
            )
        )


def _trigger_shockwave(level):
    radius = int(round((80 + level * 30) * 1.5 * _weapon_range_multiplier()))
    damage = _scaled_damage(1.5 + level * 1.0)
    for enemy in list(_active_enemies()):
        dx = enemy.x - _player.x
        dy = _player.y - enemy.y
        if dx * dx + dy * dy <= radius * radius:
            _damage_enemy(enemy, damage)
    _skill_rings.append({
        "x": _player.x,
        "y": _player.y,
        "radius": radius,
        "remaining": 0.48,
        "duration": 0.48,
        "color": (255, 229, 132),
    })


def _update_shuriken(delta_time, level):
    for enemy_id in list(_shuriken_cooldowns):
        remaining = _shuriken_cooldowns[enemy_id] - delta_time
        if remaining <= 0:
            del _shuriken_cooldowns[enemy_id]
        else:
            _shuriken_cooldowns[enemy_id] = remaining

    count = level
    orbit_radius = (52 + level * 19) * _weapon_range_multiplier()
    shuriken_hit_radius = 25 * _weapon_range_multiplier()
    orbit_speed = 2.4 + level * 0.55
    for index in range(count):
        angle = _elapsed * orbit_speed + math.tau * index / count
        shuriken_x = _player.x + math.cos(angle) * orbit_radius
        shuriken_y = _player.y + math.sin(angle) * orbit_radius
        for enemy in list(_active_enemies()):
            dx = enemy.x - shuriken_x
            dy = enemy.y - shuriken_y
            if dx * dx + dy * dy > shuriken_hit_radius ** 2 or id(enemy) in _shuriken_cooldowns:
                continue
            damage = _scaled_damage(1.5 + level * 0.55)
            _damage_enemy(enemy, damage)
            _shuriken_cooldowns[id(enemy)] = 0.55


def _companion_positions(level):
    positions = []
    for index in range(level):
        angle = _elapsed * 0.9 + math.tau * index / max(1, level)
        positions.append((
            _player.x + math.cos(angle) * 86,
            _player.y + math.sin(angle) * 86,
        ))
    return positions


def _update_companions(delta_time, level):
    while len(_companion_timers) < level:
        _companion_timers.append(0.0)
    enemies = [enemy for enemy in _active_enemies() if not isinstance(enemy, SupplyChest)]
    for index, (companion_x, companion_y) in enumerate(_companion_positions(level)):
        _companion_timers[index] = max(0.0, _companion_timers[index] - delta_time)
        if _companion_timers[index] > 0 or not enemies:
            continue
        target = min(
            enemies,
            key=lambda enemy: (enemy.x - companion_x) ** 2 + (enemy.y - companion_y) ** 2,
        )
        distance = math.hypot(target.x - companion_x, target.y - companion_y)
        range_multiplier = _weapon_range_multiplier()
        if distance > 720 * range_multiplier:
            continue
        _projectiles.append(
            CompanionBullet(companion_x, companion_y, target.x, target.y,
                            damage=2.0 + level * 0.55,
                            image_size=8 * range_multiplier,
                            max_distance=700 * range_multiplier)
        )
        _companion_timers[index] = max(0.5, 0.72 - (level - 1) * 0.055)


def _update_ability_effects(delta_time):
    global _bomb_timer, _shockwave_timer, _ice_burst_timer
    global _lightning_timer, _lightning_arcs

    _laser_beams[:] = [beam for beam in _laser_beams if beam.update(delta_time)]
    for arc in _lightning_arcs:
        arc["remaining"] -= delta_time
    _lightning_arcs[:] = [arc for arc in _lightning_arcs if arc["remaining"] > 0]
    for ring in _skill_rings:
        ring["remaining"] -= delta_time
    _skill_rings[:] = [ring for ring in _skill_rings if ring["remaining"] > 0]

    lightning_level = _player.ability_levels["chain_lightning"]
    if lightning_level:
        _lightning_timer += delta_time
        lightning_interval = _skill_cooldown(max(1.35, 3.6 - (lightning_level - 1) * 0.55))
        if _lightning_timer >= lightning_interval and _fire_chain_lightning(lightning_level):
            _lightning_timer = 0.0

    ice_level = _player.ability_levels["ice"]
    if ice_level:
        for enemy_id in list(_ice_damage_cooldowns):
            remaining = _ice_damage_cooldowns[enemy_id] - delta_time
            if remaining <= 0:
                del _ice_damage_cooldowns[enemy_id]
            else:
                _ice_damage_cooldowns[enemy_id] = remaining

        if _ice_burst_timer < ICE_BURST_DURATION:
            _damage_ice_pulse(ice_level)

        _ice_burst_timer += delta_time
        ice_interval = max(
            ICE_BURST_DURATION + ICE_BURST_GAP,
            _skill_cooldown(max(0.75, 1.5 - (ice_level - 1) * 0.12)),
        )
        if _ice_burst_timer >= ice_interval:
            _ice_burst_timer %= ice_interval
    else:
        _ice_burst_timer = 0.0
        _ice_damage_cooldowns.clear()

    bomb_level = _player.ability_levels["bomb"]
    if bomb_level:
        _bomb_timer += delta_time
        bomb_interval = _skill_cooldown(max(0.7, 5.2 * (0.82 ** (bomb_level - 1))))
        if _bomb_timer >= bomb_interval:
            _bomb_timer = 0.0
            _fire_bombs(bomb_level)

    shockwave_level = _player.ability_levels["shockwave"]
    if shockwave_level:
        _shockwave_timer += delta_time
        shockwave_interval = _skill_cooldown(max(0.8, 3.0 - (shockwave_level - 1) * 0.4))
        if _shockwave_timer >= shockwave_interval:
            _shockwave_timer = 0.0
            _trigger_shockwave(shockwave_level)

    shuriken_level = _player.ability_levels["shuriken"]
    if shuriken_level:
        _update_shuriken(delta_time, shuriken_level)

    companion_level = _player.ability_levels["companion"]
    if companion_level:
        _update_companions(delta_time, companion_level)


def _fire_chain_lightning(level):
    candidates = [enemy for enemy in _active_enemies() if not isinstance(enemy, SupplyChest)]
    if not candidates:
        return False

    range_multiplier = _weapon_range_multiplier()
    start_range = (480 + level * 35) * range_multiplier
    first_target = min(
        candidates,
        key=lambda enemy: (enemy.x - _player.x) ** 2 + (enemy.y - _player.y) ** 2,
    )
    if (first_target.x - _player.x) ** 2 + (first_target.y - _player.y) ** 2 > start_range ** 2:
        return False

    max_targets = 2 + level
    jump_range = (190 + level * 32) * range_multiplier
    hit_targets = set()
    source_x, source_y = _player.x, _player.y
    current_target = first_target
    for chain_index in range(max_targets):
        if current_target is None or id(current_target) in hit_targets:
            break

        _add_lightning_arc(source_x, source_y, current_target.x, current_target.y)
        damage = _scaled_damage((4.2 + level * 1.55) * (0.9 ** chain_index))
        _damage_enemy(current_target, damage)
        hit_targets.add(id(current_target))
        source_x, source_y = current_target.x, current_target.y

        remaining_targets = [
            enemy for enemy in _active_enemies()
            if not isinstance(enemy, SupplyChest) and id(enemy) not in hit_targets
        ]
        current_target = min(
            remaining_targets,
            key=lambda enemy: (enemy.x - source_x) ** 2 + (enemy.y - source_y) ** 2,
            default=None,
        )
        if (current_target is not None
                and (current_target.x - source_x) ** 2 + (current_target.y - source_y) ** 2 > jump_range ** 2):
            current_target = None

    return bool(hit_targets)


def _add_lightning_arc(start_x, start_y, end_x, end_y):
    dx = end_x - start_x
    dy = end_y - start_y
    distance = math.hypot(dx, dy) or 1
    perpendicular_x = -dy / distance
    perpendicular_y = dx / distance
    segment_count = max(6, min(15, int(distance / 24)))
    jitter_limit = min(42, 22 + distance * 0.035)
    points = [(start_x, start_y)]
    for index in range(1, segment_count):
        progress = index / segment_count
        side = -1 if index % 2 else 1
        jitter = side * random.uniform(jitter_limit * 0.35, jitter_limit)
        points.append((
            start_x + dx * progress + perpendicular_x * jitter,
            start_y + dy * progress + perpendicular_y * jitter,
        ))
    points.append((end_x, end_y))

    branches = []
    main_branch_index = max(2, min(segment_count - 2, segment_count // 2))
    for index in range(2, segment_count - 1):
        if index != main_branch_index and random.random() > 0.18:
            continue
        anchor_x, anchor_y = points[index]
        direction = random.choice((-1, 1))
        branch_length = random.uniform(24, 52)
        kink_x = anchor_x + perpendicular_x * direction * branch_length * 0.55
        kink_y = anchor_y + perpendicular_y * direction * branch_length * 0.55
        tip_x = kink_x + perpendicular_x * direction * branch_length * 0.45 + dx / distance * random.uniform(8, 24)
        tip_y = kink_y + perpendicular_y * direction * branch_length * 0.45 + dy / distance * random.uniform(8, 24)
        branches.append(((anchor_x, anchor_y), (kink_x, kink_y), (tip_x, tip_y)))

    _lightning_arcs.append({"points": points, "branches": branches, "remaining": 0.18})


def _damage_ice_pulse(level):
    radius = (80 + level * 32) * 1.5 * _weapon_range_multiplier()
    radius_squared = radius * radius
    damage = _scaled_damage(1.4 + level * 0.7)
    for enemy in list(_active_enemies()):
        if isinstance(enemy, SupplyChest) or id(enemy) in _ice_damage_cooldowns:
            continue
        dx = enemy.x - _player.x
        dy = enemy.y - _player.y
        if dx * dx + dy * dy <= radius_squared:
            _damage_enemy(enemy, damage)
            _ice_damage_cooldowns[id(enemy)] = ICE_BURST_DURATION + ICE_BURST_GAP


def _skill_cooldown(base_interval):
    cooldown_level = _player.ability_levels["cooldown_reduction"]
    return base_interval * max(0.5, 1.0 - cooldown_level * 0.1)


def _update_experience_orbs(delta_time):
    global _level_up_pending, _upgrade_choices

    remaining_orbs = []
    magnet_level = _player.ability_levels["magnet"]
    magnet_radius = 120 + magnet_level * 100 if magnet_level else 0
    pull_speed = 220 + magnet_level * 120
    for orb in _experience_orbs:
        distance_squared = (_player.x - orb.x) ** 2 + (_player.y - orb.y) ** 2
        if magnet_level and distance_squared <= magnet_radius ** 2:
            orb.update(delta_time, _player.x, _player.y, pull_speed)
        else:
            orb.update(delta_time)

        distance_squared = (_player.x - orb.x) ** 2 + (_player.y - orb.y) ** 2
        if distance_squared > ExperienceOrb.PICKUP_RADIUS ** 2:
            remaining_orbs.append(orb)
            continue

        audio_manager.play_sound("experience_gem")
        _grant_experience(orb.value)

    _experience_orbs[:] = remaining_orbs
    if _level_up_pending and not _upgrade_choices:
        _roll_upgrade_choices()


def _grant_experience(value):
    global _level_up_pending, _upgrade_choices

    starting_level = _player.level
    experience_level = _player.ability_levels["experience_gain"]
    experience_multiplier = 1.0 + experience_level * 0.2
    _player.experience += value * experience_multiplier
    while _player.experience >= _player.level * 5:
        _player.experience -= _player.level * 5
        _player.level += 1
        _level_up_pending += 1
    if _player.level > starting_level:
        audio_manager.play_sound("level_up")
    if _level_up_pending and not _upgrade_choices:
        _roll_upgrade_choices()


def _update_recovery_items(delta_time):
    remaining_items = []
    for item in _recovery_items:
        item.update(delta_time)
        distance_squared = (_player.x - item.x) ** 2 + (_player.y - item.y) ** 2
        if distance_squared <= item.PICKUP_RADIUS ** 2:
            if isinstance(item, ExperienceVacuumItem):
                total_experience = sum(orb.value for orb in _experience_orbs)
                if total_experience:
                    audio_manager.play_sound("experience_gem")
                    _grant_experience(total_experience)
                _experience_orbs.clear()
            else:
                _player.health = min(_player.max_health, _player.health + item.HEAL_AMOUNT)
        else:
            remaining_items.append(item)
    _recovery_items[:] = remaining_items


def _roll_upgrade_choices():
    global _level_up_pending, _upgrade_choices

    ability_levels = _player.ability_levels
    eligible = [
        ability_id for ability_id in _UPGRADE_IDS
        if ability_levels[ability_id] < (MAX_REVIVE_LEVEL if ability_id == "revive" else MAX_ABILITY_LEVEL)
        and not (ability_id == "revive" and _revive_used)
        and not (ability_id == "axe_upgrade" and ability_levels["laser"] > 0)
        and not (ability_id == "laser" and ability_levels["axe_upgrade"] > 0)
    ]
    _upgrade_choices = random.sample(eligible, min(3, len(eligible)))
    if not _upgrade_choices:
        _level_up_pending = 0


def _select_upgrade(index):
    global _level_up_pending, _upgrade_choices, _bomb_timer, _shockwave_timer
    global _attack_timer, _ice_burst_timer

    if not _level_up_pending or not 0 <= index < len(_upgrade_choices):
        return

    ability_id = _upgrade_choices[index]
    _upgrade_history.append(ability_id)
    if ability_id == "ice" and _player.ability_levels["ice"] == 0:
        _ice_burst_timer = ICE_BURST_DURATION
    if ability_id == "laser" and _player.ability_levels["laser"] == 0:
        _player.ability_levels["axe_upgrade"] = 0
        _player.axe_damage = 4
        _player.axe_speed = 520
        _player.axe_range = 460
        _player.attack_range = Player.ATTACK_RANGE
        _player.attack_interval = 0.62
        _attack_timer = 0.0

    _player.ability_levels[ability_id] += 1
    level = _player.ability_levels[ability_id]
    if ability_id == "max_health":
        _player.max_health += 20
    elif ability_id == "bomb":
        _bomb_timer = 0.0
    elif ability_id == "shockwave":
        _shockwave_timer = 0.0

    _level_up_pending -= 1
    if _level_up_pending:
        _roll_upgrade_choices()
    else:
        _upgrade_choices = []


def _spawn_slime(is_night):
    if _stage < 1 or _stage > 3:
        return

    view_left = _camera.x
    view_bottom = _camera.y
    view_right = view_left + SCREEN_WIDTH
    view_top = view_bottom + SCREEN_HEIGHT
    edge = random.randrange(4)
    if edge == 0:
        x = random.randint(int(view_left), int(view_right))
        y = min(WORLD_HEIGHT - 1, int(view_top + 12))
    elif edge == 1:
        x = random.randint(int(view_left), int(view_right))
        y = max(1, int(view_bottom - 12))
    elif edge == 2:
        x = min(WORLD_WIDTH - 1, int(view_right + 12))
        y = random.randint(int(view_bottom), int(view_top))
    else:
        x = max(1, int(view_left - 12))
        y = random.randint(int(view_bottom), int(view_top))

    roll = random.random()
    if _stage == 1:
        red = is_night and roll < 0.35
        _slimes.append(Slime("slime_red.png" if red else "slime_green.png", x, y,
                             speed=82 if red else 60, health=4 if red else 3))
    elif _stage == 2:
        if roll < 0.65:
            _slimes.append(Slime("slime_red.png" if is_night and roll < 0.25 else "slime_green.png",
                                 x, y, speed=82 if is_night and roll < 0.25 else 62,
                                 health=4 if is_night and roll < 0.25 else 3))
        else:
            _slimes.append(Bat(x, y))
    elif _stage == 3:
        if roll < 0.45:
            _slimes.append(Slime("slime_red.png" if is_night and roll < 0.15 else "slime_green.png",
                                 x, y, speed=84 if is_night and roll < 0.15 else 64,
                                 health=7 if is_night and roll < 0.15 else 5))
        elif roll < 0.78:
            _slimes.append(Bat(x, y, speed=1575, health=3))
        else:
            _slimes.append(Golem(x, y, health=48))


def _draw_background(is_night):
    clear_canvas()
    if is_night:
        ground = (25, 47, 42)
        patch_a = (34, 62, 46)
        patch_b = (29, 55, 45)
        accent = (110, 150, 88)
    else:
        ground = (48, 83, 55)
        patch_a = (57, 96, 59)
        patch_b = (42, 75, 52)
        accent = (143, 180, 90)

    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, *ground, filled=True)
    for x, y, width, height, variant in _floor_details:
        screen_x, screen_y = _camera.world_to_screen(x, y)
        if screen_x + width < 0 or screen_x > SCREEN_WIDTH or screen_y + height < 0 or screen_y > SCREEN_HEIGHT:
            continue
        color = patch_a if variant else patch_b
        draw_rectangle(screen_x, screen_y, screen_x + width, screen_y + height, *color, filled=True)

    left, bottom = _camera.world_to_screen(0, 0)
    right, top = _camera.world_to_screen(WORLD_WIDTH, WORLD_HEIGHT)
    if 0 <= left <= SCREEN_WIDTH:
        draw_line(left, 0, left, SCREEN_HEIGHT, *accent)
    if 0 <= bottom <= SCREEN_HEIGHT:
        draw_line(0, bottom, SCREEN_WIDTH, bottom, *accent)
    if 0 <= right <= SCREEN_WIDTH:
        draw_line(right, 0, right, SCREEN_HEIGHT, *accent)
    if 0 <= top <= SCREEN_HEIGHT:
        draw_line(0, top, SCREEN_WIDTH, top, *accent)


def _draw_hud(is_night):
    pixel_ui.draw_text("체력", 28, SCREEN_HEIGHT - 42, (250, 220, 184), scale=0.9)
    pixel_ui.draw_bar(
        76,
        SCREEN_HEIGHT - 44,
        220,
        16,
        _player.health / _player.max_health,
        (214, 83, 74),
    )
    level_y = SCREEN_HEIGHT - 76
    pixel_ui.draw_text("레벨", 28, level_y, (250, 220, 184), scale=0.9)
    pixel_ui.draw_text(str(_player.level), 78, level_y, (255, 227, 120), scale=0.9)
    needed_experience = _player.level * 5
    pixel_ui.draw_bar(
        116,
        level_y + 8,
        150,
        10,
        _player.experience / needed_experience,
        (146, 205, 103),
    )

    cycle_length = NIGHT_SECONDS + DAY_SECONDS
    cycle_time = _elapsed % cycle_length
    is_night_now = cycle_time >= DAY_SECONDS
    pixel_ui.draw_text(
        "밤" if is_night_now else "낮",
        SCREEN_WIDTH - 154,
        SCREEN_HEIGHT - 41,
        (171, 210, 149) if is_night_now else (255, 221, 130),
        scale=1.1,
    )
    pixel_ui.draw_bar(
        SCREEN_WIDTH - 154,
        SCREEN_HEIGHT - 64,
        126,
        8,
        cycle_time / cycle_length,
        (147, 190, 130) if is_night else (234, 190, 89),
        background=(28, 42, 35),
    )
    if _boss is not None:
        boss_bar_width = 420
        boss_bar_x = (SCREEN_WIDTH - boss_bar_width) // 2
        boss_name = "슬라임킹" if isinstance(_boss, SlimeKing) else ("뱀파이어" if isinstance(_boss, VampireBoss) else "세계수")
        pixel_ui.draw_text_center(boss_name, SCREEN_WIDTH / 2, SCREEN_HEIGHT - 34, (255, 215, 104), scale=0.95)
        pixel_ui.draw_bar(
            boss_bar_x,
            SCREEN_HEIGHT - 58,
            boss_bar_width,
            14,
            _boss.health / _boss.MAX_HEALTH,
            (205, 76, 110),
            background=(45, 28, 40),
        )
        if _boss_clone is not None:
            pixel_ui.draw_bar(
                boss_bar_x,
                SCREEN_HEIGHT - 78,
                boss_bar_width,
                10,
                _boss_clone.health / _boss_clone.MAX_HEALTH,
                (226, 95, 137),
                background=(45, 28, 40),
            )
    pixel_ui.draw_text(f"{_stage} 스테이지", 28, SCREEN_HEIGHT - 108, (255, 227, 120), scale=0.9)
    if _invincible:
        pixel_ui.draw_text("무적 ON", SCREEN_WIDTH - 280, SCREEN_HEIGHT - 42, (126, 230, 166), scale=0.85)


def _draw_level_up():
    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 17, 18, 185, filled=True)
    draw_rectangle(220, 204, 1060, 516, 25, 43, 37, 250, filled=True)
    draw_rectangle(220, 204, 1060, 516, 199, 157, 86)
    pixel_ui.draw_text_center("레벨 상승", SCREEN_WIDTH / 2, 462, (255, 227, 120), scale=1.5)
    pixel_ui.draw_text_center("1 2 3 중 선택", SCREEN_WIDTH / 2, 428, (226, 218, 172), scale=1.0)

    card_width = 236
    gap = 22
    total_width = len(_upgrade_choices) * card_width + max(0, len(_upgrade_choices) - 1) * gap
    first_x = (SCREEN_WIDTH - total_width) // 2
    for index, upgrade in enumerate(_upgrade_choices):
        x = first_x + index * (card_width + gap)
        pixel_ui.draw_bar(x, 238, card_width, 180, 0, (146, 205, 103), background=(38, 63, 49))
        pixel_ui.draw_text(str(index + 1), x + 14, 386, (255, 227, 120), scale=0.9)
        icon = _skill_icons.get(upgrade)
        if icon is None:
            icon = load_image(asset_path(f"skill_{upgrade}.png"))
            _skill_icons[upgrade] = icon
        icon.draw(x + 50, 365, 52, 52)
        title, description = _UPGRADE_INFO[upgrade]
        current_level = _player.ability_levels[upgrade]
        max_level = MAX_REVIVE_LEVEL if upgrade == "revive" else MAX_ABILITY_LEVEL
        description_scale = min(0.78, (card_width - 32) / (len(description) * 22))
        pixel_ui.draw_text(
            title,
            x + 88,
            356,
            (242, 239, 213),
            scale=0.95,
        )
        pixel_ui.draw_text(
            description,
            x + 16,
            302,
            (145, 220, 177),
            scale=description_scale,
            spacing=0,
        )
        pixel_ui.draw_text(
            f"레벨 {current_level + 1} / {max_level}",
            x + 18,
            260,
            (255, 227, 120),
            scale=0.85,
        )


def _draw_poison_cloud():
    if not isinstance(_boss, WorldTreeBoss):
        return

    margin = int(round(_world_poison_margin))
    if margin <= 0:
        return

    left_bottom = _camera.world_to_screen(margin, margin)
    right_top = _camera.world_to_screen(WORLD_WIDTH - margin, WORLD_HEIGHT - margin)
    left_x = max(0, int(round(left_bottom[0])))
    bottom_y = max(0, int(round(left_bottom[1])))
    right_x = min(SCREEN_WIDTH, int(round(right_top[0])))
    top_y = min(SCREEN_HEIGHT, int(round(right_top[1])))

    if left_x > 0:
        draw_rectangle(0, 0, left_x, SCREEN_HEIGHT, 73, 55, 118, 165, filled=True)
    if right_x < SCREEN_WIDTH:
        draw_rectangle(right_x, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 73, 55, 118, 165, filled=True)
    if bottom_y > 0:
        draw_rectangle(0, 0, SCREEN_WIDTH, bottom_y, 73, 55, 118, 165, filled=True)
    if top_y < SCREEN_HEIGHT:
        draw_rectangle(0, top_y, SCREEN_WIDTH, SCREEN_HEIGHT, 73, 55, 118, 165, filled=True)

    for index in range(48):
        angle = math.tau * index / 48 + _elapsed * (0.12 + (index % 3) * 0.025)
        phase = math.sin(_elapsed * 2.4 + index * 0.71)
        cloud_x = left_x + (right_x - left_x) * ((index * 37) % 100) / 100
        cloud_y = bottom_y + (top_y - bottom_y) * ((index * 61) % 100) / 100
        if index % 4 == 0:
            cloud_x = left_x + math.cos(angle) * 28
        elif index % 4 == 1:
            cloud_x = right_x - math.cos(angle) * 28
        elif index % 4 == 2:
            cloud_y = bottom_y + math.sin(angle) * 28
        else:
            cloud_y = top_y - math.sin(angle) * 28
        draw_circle(int(round(cloud_x)), int(round(cloud_y)),
                    10 + int(round(5 * phase)),
                    125, 92, 162, 115, True)


def _draw_skill_effects():
    global _shuriken_image

    if _root_snare_remaining > 0:
        screen_x, screen_y = _camera.world_to_screen(_player.x, _player.y)
        phase = _elapsed * 5.0
        for loop_index, radius in enumerate((26, 34, 29)):
            points = []
            for point_index in range(13):
                angle = math.tau * point_index / 12 + phase + loop_index * 1.7
                x = screen_x + math.cos(angle) * radius
                y = screen_y + math.sin(angle) * radius * 0.62
                points.append((int(round(x)), int(round(y))))
            for start, end in zip(points, points[1:]):
                draw_line(start[0], start[1], end[0], end[1], 91, 132, 48)
                if loop_index == 1:
                    draw_line(start[0], start[1] - 2, end[0], end[1] - 2, 157, 194, 75)

    ice_level = _player.ability_levels["ice"]
    burst_age = _ice_burst_timer
    burst_duration = ICE_BURST_DURATION
    if ice_level and burst_age < burst_duration:
        screen_x, screen_y = _camera.world_to_screen(_player.x, _player.y)
        center_x = int(round(screen_x))
        center_y = int(round(screen_y))
        ice_radius = int(round((80 + ice_level * 32) * 1.5 * _weapon_range_multiplier()))
        progress = burst_age / burst_duration
        burst_radius = max(8, int(round(ice_radius * progress)))
        shard_count = 12 + ice_level * 2
        for index in range(shard_count):
            angle = math.tau * index / shard_count + _elapsed * 0.45
            spread = ((index * 7) % 5 - 2) * 5
            shard_radius = max(4, burst_radius + spread)
            frost_x = center_x + math.cos(angle) * shard_radius
            frost_y = center_y + math.sin(angle) * shard_radius
            draw_circle(
                int(round(frost_x)),
                int(round(frost_y)),
                max(2, int(round(5 * (1 - progress)))),
                113,
                211,
                255,
                210,
                True,
            )
            if index % 3 == 0:
                inner_x = center_x + math.cos(angle) * shard_radius * 0.72
                inner_y = center_y + math.sin(angle) * shard_radius * 0.72
                draw_circle(
                    int(round(inner_x)),
                    int(round(inner_y)),
                    2,
                    213,
                    247,
                    255,
                    230,
                    True,
                )

    for slime in _slimes:
        if getattr(slime, "freeze_remaining", 0.0) <= 0:
            continue
        screen_x, screen_y = _camera.world_to_screen(slime.x, slime.y)
        radius = int(getattr(slime, "draw_size", 64) / 2 + 8)
        draw_circle(int(screen_x), int(screen_y), radius, 130, 226, 255, 230)
        for shard_index in range(4):
            angle = math.tau * shard_index / 4 + _elapsed
            shard_x = screen_x + math.cos(angle) * radius
            shard_y = screen_y + math.sin(angle) * radius
            draw_circle(int(shard_x), int(shard_y), 4, 205, 248, 255, 235, True)

    shuriken_level = _player.ability_levels["shuriken"]
    if shuriken_level:
        if _shuriken_image is None:
            _shuriken_image = load_image(asset_path("shuriken.png"))
        count = shuriken_level
        radius = (52 + shuriken_level * 19) * _weapon_range_multiplier()
        speed = 2.4 + shuriken_level * 0.55
        for index in range(count):
            angle = _elapsed * speed + math.tau * index / count
            x = _player.x + math.cos(angle) * radius
            y = _player.y + math.sin(angle) * radius
            draw_shuriken(_shuriken_image, _camera, x, y, angle * 3,
                          size=34 * _weapon_range_multiplier())

    for ring in _skill_rings:
        progress = 1 - ring["remaining"] / ring["duration"]
        radius = max(2, int(round(ring["radius"] * progress)))
        screen_x, screen_y = _camera.world_to_screen(ring["x"], ring["y"])
        draw_circle(int(round(screen_x)), int(round(screen_y)), radius, *ring["color"], 220)

    for arc in _lightning_arcs:
        brightness = max(0.35, arc["remaining"] / 0.18)
        for bolt in (arc["points"], *arc["branches"]):
            points = [_camera.world_to_screen(x, y) for x, y in bolt]
            for start, end in zip(points, points[1:]):
                delta_x = end[0] - start[0]
                delta_y = end[1] - start[1]
                length = math.hypot(delta_x, delta_y) or 1
                normal_x = -delta_y / length
                normal_y = delta_x / length
                for offset in (-4, 0, 4):
                    draw_line(
                        int(start[0] + normal_x * offset),
                        int(start[1] + normal_y * offset),
                        int(end[0] + normal_x * offset),
                        int(end[1] + normal_y * offset),
                        20,
                        int(90 + 100 * brightness),
                        255,
                    )
                draw_line(int(start[0]), int(start[1]), int(end[0]), int(end[1]),
                          int(155 + 100 * brightness), int(225 + 30 * brightness), 255)

    for boss_actor in (_boss, _boss_clone):
        if isinstance(boss_actor, VampireBoss) and boss_actor.drain_remaining > 0:
            boss_x, boss_y = _camera.world_to_screen(boss_actor.x, boss_actor.y)
            player_x, player_y = _camera.world_to_screen(_player.x, _player.y)
            draw_circle(
                int(boss_x),
                int(boss_y),
                int(_effective_attack_range() * DRAIN_BREAK_RANGE_MULTIPLIER),
                238,
                45,
                70,
                150,
            )
            delta_x = player_x - boss_x
            delta_y = player_y - boss_y
            distance = math.hypot(delta_x, delta_y) or 1
            perpendicular_x = -delta_y / distance
            perpendicular_y = delta_x / distance
            for offset in range(-4, 5):
                if offset == 0:
                    color = (255, 190, 190)
                elif abs(offset) <= 2:
                    color = (238, 45, 70)
                else:
                    color = (128, 18, 38)
                draw_line(
                    int(boss_x + perpendicular_x * offset),
                    int(boss_y + perpendicular_y * offset),
                    int(player_x + perpendicular_x * offset),
                    int(player_y + perpendicular_y * offset),
                    *color,
                )

    if isinstance(_boss, WorldTreeBoss):
        for burst in _root_bursts:
            screen_x, screen_y = _camera.world_to_screen(burst["x"], burst["y"])
            progress = 1 - burst["remaining"] / burst["duration"]
            color = burst.get("color", (127, 190, 91))
            if burst["triggered"]:
                pulse = max(0.0, min(1.0, burst["remaining"] / 0.32))
                for index in range(10):
                    angle = math.tau * index / 10
                    branch_x = screen_x + math.cos(angle) * 40 * (1 - pulse)
                    branch_y = screen_y + math.sin(angle) * 40 * (1 - pulse)
                    draw_circle(int(round(branch_x)), int(round(branch_y)),
                                int(round(12 * pulse)), *color, 220, True)
            else:
                radius = int(round(burst["radius"] * progress))
                draw_circle(int(round(screen_x)), int(round(screen_y)),
                            max(8, radius), *color, 120, True)


def _draw_game_over():
    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 17, 18, 185, filled=True)
    panel_left, panel_bottom = 350, 190
    panel_right, panel_top = 930, 530
    draw_rectangle(panel_left, panel_bottom, panel_right, panel_top, 25, 43, 37, 248, filled=True)
    draw_rectangle(panel_left, panel_bottom, panel_right, panel_top, 199, 110, 80)
    pixel_ui.draw_text_center("모험 종료", SCREEN_WIDTH / 2, 465, (244, 139, 102), scale=1.5)
    pixel_ui.draw_text_center(
        f"레벨 {_player.level}  ·  스테이지 {_stage}",
        SCREEN_WIDTH / 2,
        425,
        (226, 218, 172),
        scale=0.9,
    )

    choices = (
        ("1  이어하기", 300),
        ("2  타이틀로", 220),
    )
    for index, (label, bottom) in enumerate(choices):
        color = (69, 103, 70) if index == _game_over_choice else (37, 61, 52)
        border = (255, 215, 104) if index == _game_over_choice else (93, 128, 99)
        draw_rectangle(430, bottom, 850, bottom + 58, *color, filled=True)
        draw_rectangle(430, bottom, 850, bottom + 58, *border)
        pixel_ui.draw_text_center(label, SCREEN_WIDTH / 2, bottom + 29, (244, 239, 213), scale=0.95)
    pixel_ui.draw_text_center("↑ / ↓ 선택  ·  Enter 확정  ·  Esc 타이틀", SCREEN_WIDTH / 2, 195, (153, 191, 142), scale=0.72)


def _draw_game_clear():
    draw_rectangle(0, 0, SCREEN_WIDTH, SCREEN_HEIGHT, 8, 17, 18, 230, filled=True)
    panel_left, panel_bottom = 190, 105
    panel_right, panel_top = 1090, 615
    draw_rectangle(panel_left, panel_bottom, panel_right, panel_top, 25, 43, 37, 250, filled=True)
    draw_rectangle(panel_left, panel_bottom, panel_right, panel_top, 255, 220, 130)
    pixel_ui.draw_text_center("GAME CLEAR", SCREEN_WIDTH / 2, 558, (255, 227, 120), scale=1.65)
    pixel_ui.draw_text_center("세계의 나무를 쓰러뜨렸다", SCREEN_WIDTH / 2, 524, (226, 218, 172), scale=0.9)

    minutes = int(_elapsed // 60)
    seconds = int(_elapsed % 60)
    pixel_ui.draw_text_center(
        f"클리어 시간  {minutes:02d}:{seconds:02d}     최종 레벨  {_player.level}",
        SCREEN_WIDTH / 2,
        475,
        (255, 227, 120),
        scale=1.0,
    )
    pixel_ui.draw_text("선택한 증강", panel_left + 60, 428, (145, 220, 177), scale=0.9)

    upgrade_counts = {}
    for ability_id in _upgrade_history:
        upgrade_counts[ability_id] = upgrade_counts.get(ability_id, 0) + 1
    picked_upgrades = list(upgrade_counts.items())
    if not picked_upgrades:
        pixel_ui.draw_text_center("기록된 증강이 없습니다", SCREEN_WIDTH / 2, 350, (190, 199, 183), scale=0.85)
    else:
        column_count = 2
        rows_per_column = (len(picked_upgrades) + column_count - 1) // column_count
        for index, (ability_id, count) in enumerate(picked_upgrades):
            column = index // rows_per_column
            row = index % rows_per_column
            x = panel_left + 68 + column * 435
            y = 390 - row * 27
            title = _UPGRADE_INFO[ability_id][0]
            pixel_ui.draw_text(f"{title}  x{count}", x, y, (232, 239, 218), scale=0.72)

    pixel_ui.draw_text_center("엔터 또는 이스케이프를 눌러 제목 화면으로", SCREEN_WIDTH / 2, 132, (153, 191, 142), scale=0.72)


def _draw_companions():
    level = _player.ability_levels["companion"]
    enemies = _active_enemies()
    for companion_x, companion_y in _companion_positions(level):
        screen_x, screen_y = _camera.world_to_screen(companion_x, companion_y)
        target = min(
            enemies,
            key=lambda enemy: (enemy.x - companion_x) ** 2 + (enemy.y - companion_y) ** 2,
            default=None,
        )
        if target is None:
            direction_x, direction_y = 1, 0
        else:
            distance = math.hypot(target.x - companion_x, target.y - companion_y) or 1
            direction_x = (target.x - companion_x) / distance
            direction_y = (target.y - companion_y) / distance

        draw_rectangle(screen_x - 8, screen_y - 12, screen_x - 3, screen_y - 4, 35, 38, 48, filled=True)
        draw_rectangle(screen_x + 3, screen_y - 12, screen_x + 8, screen_y - 4, 35, 38, 48, filled=True)
        draw_rectangle(screen_x - 9, screen_y - 5, screen_x + 9, screen_y + 7, 45, 114, 139, filled=True)
        draw_circle(int(screen_x), int(screen_y + 12), 7, 238, 193, 151, 255, True)
        draw_rectangle(screen_x - 7, screen_y + 13, screen_x + 7, screen_y + 17, 42, 34, 34, filled=True)
        gun_x = screen_x + direction_x * 15
        gun_y = screen_y + direction_y * 15
        draw_line(screen_x + direction_x * 5, screen_y + direction_y * 5,
                  gun_x, gun_y, 43, 45, 48)
        draw_circle(int(gun_x), int(gun_y), 2, 255, 219, 118, 255, True)


def draw():
    is_night = _elapsed % (NIGHT_SECONDS + DAY_SECONDS) >= DAY_SECONDS
    _draw_background(is_night)
    _draw_poison_cloud()
    for orb in _experience_orbs:
        orb.draw(_camera)
    for chest in _chests:
        chest.draw(_camera)
    for item in _recovery_items:
        item.draw(_camera)
    actors = [(slime.y, slime) for slime in _slimes]
    if _boss is not None:
        actors.append((_boss.y, _boss))
    if _boss_clone is not None:
        actors.append((_boss_clone.y, _boss_clone))
    actors.append((_player.y, _player))
    for _, actor in sorted(actors, key=lambda item: item[0]):
        actor.draw(_camera)
    _draw_companions()
    _draw_skill_effects()
    for projectile in _projectiles:
        projectile.draw(_camera)
    for beam in _laser_beams:
        beam.draw(_camera)

    _draw_hud(is_night)
    if _game_clear:
        _draw_game_clear()
    elif _game_over:
        _draw_game_over()
    elif _level_up_pending:
        _draw_level_up()


def _spawn_vampire_bat_swarm(orientation, safe_lane=4):
    lane_count = 9
    bat_spacing = 56
    bats_per_line = math.ceil((WORLD_WIDTH + 80) / bat_spacing)
    lane_spacing_y = (WORLD_HEIGHT - 240) / (lane_count - 1)
    lane_spacing_x = (WORLD_WIDTH - 240) / (lane_count - 1)
    if orientation == "horizontal":
        for lane in range(lane_count):
            if lane == safe_lane:
                continue
            y = 120 + lane * lane_spacing_y
            for bat_index in range(bats_per_line):
                x = -80 + bat_index * bat_spacing
                _projectiles.append(BossBatProjectile(x, y, 1, 0, speed=760))
    elif orientation == "vertical":
        for lane in range(lane_count):
            if lane == safe_lane:
                continue
            x = 120 + lane * lane_spacing_x
            for bat_index in range(bats_per_line):
                y = WORLD_HEIGHT + 80 - bat_index * bat_spacing
                _projectiles.append(BossBatProjectile(x, y, 0, -1, speed=760))


def _spawn_world_root_bind(boss_actor):
    dx = _player.x - boss_actor.x
    dy = _player.y - boss_actor.y
    distance = math.hypot(dx, dy) or 1
    perpendicular_x = -dy / distance
    perpendicular_y = dx / distance
    target_offsets = (-64, 0, 64) if boss_actor.phase_two else (0,)
    for offset in target_offsets:
        _projectiles.append(WorldRootProjectile(
            boss_actor.x,
            boss_actor.y,
            _player.x + perpendicular_x * offset,
            _player.y + perpendicular_y * offset,
            speed=340 if boss_actor.phase_two else 300,
            damage=22 if boss_actor.phase_two else 18,
            snare_duration=1.6 if boss_actor.phase_two else 1.35,
        ))
    _skill_rings.append({
        "x": boss_actor.x,
        "y": boss_actor.y,
        "radius": 115,
        "remaining": 0.3,
        "duration": 0.3,
        "color": (145, 221, 88),
    })


def _apply_boss_pattern(event, event_x, event_y, boss_actor=None):
    global _world_poison_margin

    if event == "bat_swarm":
        _spawn_vampire_bat_swarm(event_x, boss_actor.bat_safe_lane)
    elif event == "blood_barrage":
        projectile_count = 24
        gap_center = boss_actor.blood_barrage_gap
        for index in range(projectile_count):
            gap_distance = min(
                (index - gap_center) % projectile_count,
                (gap_center - index) % projectile_count,
            )
            if gap_distance <= 1:
                continue
            angle = math.tau * index / projectile_count
            _projectiles.append(BloodProjectile(
                event_x,
                event_y,
                math.cos(angle),
                math.sin(angle),
                speed=265,
            ))
        _skill_rings.append({
            "x": event_x,
            "y": event_y,
            "radius": 105,
            "remaining": 0.42,
            "duration": 0.42,
            "color": (208, 54, 75),
        })


def _summon_world_minions(x, y):
    remaining_slots = MAX_SLIMES - len(_slimes)
    if _stage == 3:
        summon_count = min(WORLD_TREE_SUMMON_COUNT, max(0, remaining_slots))
    elif _stage == 2:
        summon_count = min(8, max(0, remaining_slots))
    else:
        summon_count = 0
    for index in range(summon_count):
        angle = math.tau * index / max(1, summon_count)
        if _stage >= 3 and index % 4 == 0:
            _slimes.append(Golem(x + math.cos(angle) * 150,
                                 y + math.sin(angle) * 150,
                                 health=48))
        else:
            _slimes.append(Bat(x + math.cos(angle) * 150,
                               y + math.sin(angle) * 150,
                               speed=1575 if _stage >= 3 else 525,
                               health=3 if _stage >= 3 else 2))


def _update_world_tree_patterns(delta_time):
    global _world_poison_margin

    if isinstance(_boss, WorldTreeBoss):
        poison_progress = min(1.0, _boss.fight_elapsed / WORLD_TREE_POISON_CENTER_SECONDS)
        target_margin = WORLD_TREE_POISON_MAX_MARGIN * poison_progress
        _world_poison_margin = target_margin

        if (_player.x < _world_poison_margin or
            _player.x > WORLD_WIDTH - _world_poison_margin or
            _player.y < _world_poison_margin or
            _player.y > WORLD_HEIGHT - _world_poison_margin):
            _damage_player(14)

    surviving_bursts = []
    for burst in _root_bursts:
        burst["remaining"] -= delta_time
        if burst["remaining"] <= 0 and not burst["triggered"]:
            burst["triggered"] = True
            if math.hypot(_player.x - burst["x"], _player.y - burst["y"]) < burst["radius"]:
                _damage_player(burst.get("damage", 22))
            burst["remaining"] = 0.32
        if burst["remaining"] > 0:
            surviving_bursts.append(burst)
    _root_bursts[:] = surviving_bursts