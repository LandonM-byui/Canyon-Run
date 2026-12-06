"""
Canyon Run

"""
import math
import random

import arcade

# Constants
WINDOW_WIDTH = 1280
WINDOW_HEIGHT = 720
WINDOW_TITLE = "Canyon Run"
PLAYER_MOVEMENT_SPEED = 5
FORWARD_SPEED = 4
WALL_SCALE = 2
MAX_SPEED = 12
CANYON_STEP = 60
EXPLOSION_DURATION = 0.75
SHAKE_DURATION = 0.35
INITIAL_SECTION_Y = 560
COUNTDOWN_SECONDS = 3
COMBO_TIMEOUT = 3
SHIELD_DURATION = 5
SHIELD_BREAK_GRACE = 0.75
WALL_BUMP_SLOW_TIME = 0.8
WALL_BUMP_SPEED_FACTOR = 0.25
WALL_BUMP_REVERSE_TIME = 0.35
WALL_BUMP_REVERSE_SPEED_FACTOR = 0.8

# Limited Atari-inspired palette.
ATARI_BACKGROUND = (8, 12, 28)
ATARI_PANEL = (18, 24, 48)
ATARI_WHITE = (240, 244, 255)
ATARI_MUTED = (170, 180, 200)
ATARI_YELLOW = (255, 220, 80)
ATARI_RED = (220, 55, 60)
ATARI_DARK_RED = (170, 35, 45)
ATARI_GREY = (128, 135, 150)
ATARI_LIGHT_GREY = (210, 215, 225)
ATARI_WALL = (72, 82, 105)
ATARI_BLUE = (45, 130, 255)
ATARI_GREEN = (60, 220, 120)
ATARI_BROWN_DARK = (82, 58, 48)
ATARI_BROWN = (132, 86, 45)
ATARI_BROWN_LIGHT = (108, 70, 38)
ATARI_ORANGE = (220, 105, 35)

# Game states
MENU = "menu"
PLAYING = "playing"
GAME_OVER = "game_over"
EXPLODING = "exploding"
COUNTDOWN = "countdown"
PAUSED = "paused"
NAME_ENTRY = "name_entry"

# Constants used to scale our sprites from their original size
TILE_SCALING = 0.5
COIN_SCALING = 0.5

# Current Speed
current_speed = 5

# Player's Sprite
# class Player(arcade.sprite):
#     def __init__(self, name_folder, name_file):
#             super().__init__()


class GameView(arcade.Window):
    """
    Main application class.
    """

    def __init__(self):

        # Call the parent class to set up the window
        super().__init__(WINDOW_WIDTH, WINDOW_HEIGHT, WINDOW_TITLE)

        self.player_sprite = None
        self.player_parts = []

        self.player_list = None

        self.wall_list = None

        # Invisible sprites used for the actual canyon collision boundaries.
        self.collision_list = None
        self.canyon_collision_list = None

        self.camera = None

        self.gui_camera = None
        self.score = 0

        self.score_text = None
        self.speed_text = None
        self.combo_text = None

        self.game_state = MENU
        self.high_score = 0
        self.high_scores = []
        self.initials = ""
        self.qualifies_for_high_score = False

        self.coin_list = None
        self.coin_collision_list = None
        self.energy_cell_parts = None
        self.shield_list = None
        self.shield_collision_list = None
        self.forward_speed = FORWARD_SPEED
        self.coin_sound = None
        self.crash_sound = None
        self.explosion_timer = 0
        self.shake_timer = 0
        self.explosion_position = (0, 0)
        self.countdown_timer = COUNTDOWN_SECONDS
        self.elapsed_time = 0
        self.combo_count = 0
        self.combo_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        self.shield_break_timer = 0
        self.wall_bump_timer = 0
        self.wall_bump_reverse_timer = 0

        self.next_section_y = INITIAL_SECTION_Y
        self.section_spacing = 400

        self.canyon_center_x = 320
        self.canyon_width = 600
        self.wall_width = 80
        self.canyon_base_x = 164
        self.canyon_target_x = 164
        self.canyon_hold_sections = 2
        self.generated_sections = []
        self.heading_angle = 90
        self.turn_rate = 240
        self.turning_left = False
        self.turning_right = False



    def setup(self):
        """Set up the game here. Call this function to restart the game."""
        self.background_color = ATARI_BACKGROUND
        # Build the speeder from simple grey and red rectangles.
        self.player_sprite = arcade.SpriteSolidColor(
            24,
            40,
            color=ATARI_GREY,
        )
        self.player_sprite.center_x = 164
        self.player_sprite.center_y = 128
        self.player_sprite.visible = True
        self.player_parts = []
        # Start the canyon centered on the speeder.
        self.canyon_center_x = self.player_sprite.center_x
        self.canyon_base_x = self.player_sprite.center_x
        self.canyon_target_x = self.canyon_base_x
        self.canyon_hold_sections = 2
        self.next_section_y = INITIAL_SECTION_Y
        self.generated_sections = []
        self.heading_angle = 90
        self.turning_left = False
        self.turning_right = False
        self.combo_count = 0
        self.combo_timer = 0
        self.shield_active = False
        self.shield_timer = 0
        self.shield_break_timer = 0
        self.wall_bump_timer = 0
        self.wall_bump_reverse_timer = 0
        self.elapsed_time = 0

        self.player_list = arcade.SpriteList()
        self.player_list.append(self.player_sprite)

        player_parts = (
            # width, height, color, local x offset, local forward offset
            (14, 8, ATARI_RED, 0, 15),
            (12, 7, ATARI_BLUE, 5, 0),
            (7, 16, ATARI_DARK_RED, -15, 0),
            (7, 16, ATARI_DARK_RED, 15, 0),
            (14, 8, ATARI_RED, 0, -15),
        )

        for width, height, color, offset_x, offset_y in player_parts:
            part = arcade.SpriteSolidColor(width, height, color=color)
            self.player_list.append(part)
            self.player_parts.append((part, offset_x, offset_y))

        self.update_player_visuals()

        self.wall_list = arcade.SpriteList(use_spatial_hash=True)
        self.collision_list = arcade.SpriteList(use_spatial_hash=True)
        self.canyon_collision_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_list = arcade.SpriteList(use_spatial_hash=True)
        self.coin_collision_list = arcade.SpriteList(use_spatial_hash=True)
        self.energy_cell_parts = arcade.SpriteList()
        self.shield_list = arcade.SpriteList(use_spatial_hash=True)
        self.shield_collision_list = arcade.SpriteList(use_spatial_hash=True)

        self.spawn_starting_oval()

        # Sounds supplied by Arcade's built-in resource library.
        self.coin_sound = arcade.load_sound(":resources:sounds/coin1.wav")
        self.crash_sound = arcade.load_sound(":resources:sounds/explosion1.wav")


        for _ in range(2):
            section = self.spawn_section(self.next_section_y)
            self.generated_sections.append(section)
            self.next_section_y += self.section_spacing

        self.forward_speed = FORWARD_SPEED

        self.camera = arcade.Camera2D()
        self.gui_camera = arcade.Camera2D()
        self.camera.position = self.player_sprite.position
        self.score = 0
        self.score_text = arcade.Text(
            f"Points: {self.score}",
            x=20,
            y=WINDOW_HEIGHT - 40,
            color=ATARI_WHITE,
            font_size=22,
        )
        self.speed_text = arcade.Text(
            f"Speed: {self.forward_speed:.1f}",
            x=20,
            y=WINDOW_HEIGHT - 70,
            color=ATARI_WHITE,
            font_size=18,
        )
        self.combo_text = arcade.Text(
            "",
            x=20,
            y=WINDOW_HEIGHT - 98,
            color=ATARI_YELLOW,
            font_size=18,
        )
        self.countdown_timer = COUNTDOWN_SECONDS
        self.game_state = COUNTDOWN

    def update_player_visuals(self):
        """Keep the colored speeder pieces aligned with its heading."""
        radians = math.radians(self.heading_angle)
        sprite_angle = (270 - self.heading_angle) % 360
        self.player_sprite.angle = sprite_angle

        for part, offset_x, offset_y in self.player_parts:
            world_x = (
                offset_x * math.cos(radians)
                - offset_y * math.sin(radians)
            )
            world_y = (
                offset_x * math.sin(radians)
                + offset_y * math.cos(radians)
            )
            part.center_x = self.player_sprite.center_x + world_x
            part.center_y = self.player_sprite.center_y + world_y
            part.angle = sprite_angle

    def spawn_starting_oval(self):
        """Create a permanent oval boundary around the starting area."""
        center_x = self.player_sprite.center_x
        center_y = self.player_sprite.center_y
        radius_x = 300
        radius_y = 180

        # Leave out 90 degrees so the oval has an opening toward the canyon.
        for degrees in (0, 45, 135, 180, 225, 270, 315):
            radians = math.radians(degrees)
            wall_x = center_x + radius_x * math.cos(radians)
            wall_y = center_y + radius_y * math.sin(radians)

            self.add_visible_wall_box(
                wall_x,
                wall_y,
                70,
                150,
                angle=degrees,
            )

        # Diagonal connectors join the upper oval walls to the first canyon
        # section, leaving the top as the forward-facing entrance.
        self.add_visible_wall_box(
            center_x - 276,
            center_y + 210,
            70,
            220,
            angle=-38,
        )
        self.add_visible_wall_box(
            center_x + 276,
            center_y + 210,
            70,
            220,
            angle=38,
        )

    def add_collision_box(self, center_x, center_y, width, height, angle=0):
        """Add an invisible rectangular obstacle to the collision list."""
        barrier = arcade.SpriteSolidColor(
            width,
            height,
            color=ATARI_WHITE,
            angle=angle,
        )
        barrier.center_x = center_x
        barrier.center_y = center_y
        self.collision_list.append(barrier)
        return barrier

    def add_visible_wall_box(self, center_x, center_y, width, height, angle=0):
        """Add a grey wall and a matching invisible collision box."""
        wall = arcade.SpriteSolidColor(
            width,
            height,
            color=ATARI_WALL,
            angle=angle,
        )
        wall.center_x = center_x
        wall.center_y = center_y
        self.wall_list.append(wall)
        barrier = self.add_collision_box(center_x, center_y, width, height, angle)
        self.canyon_collision_list.append(barrier)
        return wall, barrier

    def spawn_debris_section(self, section_y):
        """Create a random three-slot debris and coin group."""
        debris_sprites = []
        collision_sprites = []
        coin_sprites = []
        coin_parts = []
        coin_collision_sprites = []
        shield_sprites = []
        shield_collision_sprites = []

        group_center_x = random.randint(
            int(self.canyon_center_x - 40),
            int(self.canyon_center_x + 40),
        )

        # Every pattern contains at least one coin; DDD is intentionally absent.
        pattern = random.choice((
            "CCC",
            "CCD",
            "CDC",
            "CDD",
            "DCC",
            "DCD",
            "DDC",
        ))

        speed_difference = max(0, self.forward_speed - FORWARD_SPEED)
        slot_spacing = min(190, 140 + speed_difference * 8)

        # Rare shield pickup for forgiving, beginner-friendly runs.
        if random.random() < 0.15:
            shield = arcade.SpriteSolidColor(
                26,
                26,
                color=(60, 220, 120),
            )
            shield.center_x = group_center_x
            shield.center_y = section_y + 170
            self.shield_list.append(shield)
            shield_sprites.append(shield)

            shield_collision = arcade.SpriteSolidColor(
                42,
                42,
                color=ATARI_GREEN,
            )
            shield_collision.center_x = shield.center_x
            shield_collision.center_y = shield.center_y
            shield_collision.visual_sprite = shield
            self.shield_collision_list.append(shield_collision)
            shield_collision_sprites.append(shield_collision)

        for slot_index, slot_type in enumerate(pattern):
            slot_x = group_center_x + (slot_index - 1) * slot_spacing

            if slot_type == "D":
                # Build each debris pile from mostly brown boxes with a small
                # orange accent, matching the original rocky sprite shape.
                debris_boxes = (
                    (-25, -10, 34, ATARI_BROWN_DARK),
                    (25, -5, 34, ATARI_BROWN),
                    (0, 25, 30, ATARI_BROWN_LIGHT),
                    (0, -30, 22, ATARI_ORANGE),
                )

                for offset_x, offset_y, box_size, box_color in debris_boxes:
                    debris_box = arcade.SpriteSolidColor(
                        box_size,
                        box_size,
                        color=box_color,
                    )
                    debris_box.center_x = slot_x + offset_x
                    debris_box.center_y = section_y + offset_y
                    self.wall_list.append(debris_box)
                    debris_sprites.append(debris_box)

                barrier = self.add_collision_box(
                    slot_x,
                    section_y,
                    120,
                    120,
                )
                collision_sprites.append(barrier)
            else:
                coin = arcade.SpriteSolidColor(
                    18,
                    24,
                    color=ATARI_BLUE,
                )
                coin.center_x = slot_x
                coin.center_y = section_y
                self.coin_list.append(coin)
                coin_sprites.append(coin)

                # Thin light-grey rectangles sandwich the blue energy cell.
                for offset_y in (-15, 15):
                    cap = arcade.SpriteSolidColor(
                        24,
                        6,
                        color=ATARI_LIGHT_GREY,
                    )
                    cap.center_x = slot_x
                    cap.center_y = section_y + offset_y
                    self.energy_cell_parts.append(cap)
                    coin_parts.append(cap)

                coin_collision = arcade.SpriteSolidColor(
                    34,
                    42,
                    color=ATARI_BLUE,
                )
                coin_collision.center_x = coin.center_x
                coin_collision.center_y = coin.center_y
                coin_collision.visual_sprite = coin
                coin_collision.energy_parts = list(coin_parts[-2:])
                self.coin_collision_list.append(coin_collision)
                coin_collision_sprites.append(coin_collision)

        return {
            "debris": debris_sprites,
            "collisions": collision_sprites,
            "coins": coin_sprites,
            "coin_parts": coin_parts,
            "coin_collisions": coin_collision_sprites,
            "shields": shield_sprites,
            "shield_collisions": shield_collision_sprites,
        }
    
    def spawn_canyon_section(self, section_y):
        """Create a pair of grey walls around the current canyon path."""

        walls = []
        collisions = []

        # Hold a side direction for several sections, then return toward the
        # starting center before choosing another side.
        if self.canyon_hold_sections > 0:
            self.canyon_hold_sections -= 1
        elif self.canyon_center_x == self.canyon_target_x:
            if self.canyon_target_x == self.canyon_base_x:
                self.canyon_target_x = self.canyon_base_x + random.choice(
                    (-240, 240)
                )
            else:
                self.canyon_target_x = self.canyon_base_x
                self.canyon_hold_sections = 1

        if self.canyon_center_x < self.canyon_target_x:
            self.canyon_center_x += min(
                CANYON_STEP,
                self.canyon_target_x - self.canyon_center_x,
            )
        elif self.canyon_center_x > self.canyon_target_x:
            self.canyon_center_x -= min(
                CANYON_STEP,
                self.canyon_center_x - self.canyon_target_x,
            )

        wall_offset = self.canyon_width / 2 + self.wall_width / 2

        wall, barrier = self.add_visible_wall_box(
            self.canyon_center_x - wall_offset,
            section_y,
            self.wall_width,
            self.section_spacing + 20,
        )
        walls.append(wall)
        collisions.append(barrier)

        wall, barrier = self.add_visible_wall_box(
            self.canyon_center_x + wall_offset,
            section_y,
            self.wall_width,
            self.section_spacing + 20,
        )
        walls.append(wall)
        collisions.append(barrier)

        return {
            "walls": walls,
            "collisions": collisions,
        }

    def spawn_section(self, section_y):
        """Create one complete canyon section."""

        canyon_part = self.spawn_canyon_section(section_y)
        debris_part = self.spawn_debris_section(section_y)

        return {
            "y": section_y,
            "walls": canyon_part["walls"],
            "collisions": (
                canyon_part["collisions"]
                + debris_part["collisions"]
            ),
            "debris": debris_part["debris"],
            "coins": debris_part["coins"],
            "coin_parts": debris_part["coin_parts"],
            "coin_collisions": debris_part["coin_collisions"],
            "shields": debris_part["shields"],
            "shield_collisions": debris_part["shield_collisions"],
        }

    def draw_menu(self):
        """Draw the title screen."""
        arcade.draw_lbwh_rectangle_filled(
            WINDOW_WIDTH / 2 - 300,
            45,
            600,
            630,
            ATARI_PANEL,
        )
        arcade.draw_text(
            "CANYON RUN",
            WINDOW_WIDTH / 2,
            615,
            ATARI_YELLOW,
            48,
            anchor_x="center",
        )
        arcade.draw_text(
            "TOP TEN PILOTS",
            WINDOW_WIDTH / 2,
            555,
            ATARI_WHITE,
            22,
            anchor_x="center",
        )

        for index in range(10):
            if index < len(self.high_scores):
                initials, score = self.high_scores[index]
                row_color = ATARI_WHITE
            else:
                initials, score = "---", "-----"
                row_color = ATARI_MUTED

            row_y = 510 - index * 34
            arcade.draw_text(
                f"{index + 1:02d}   {initials:<3}   {score:>5}",
                WINDOW_WIDTH / 2,
                row_y,
                row_color,
                18,
                anchor_x="center",
            )

        arcade.draw_text(
            "ENTER: START RUN",
            WINDOW_WIDTH / 2,
            105,
            ATARI_YELLOW,
            20,
            anchor_x="center",
        )
        arcade.draw_text(
            "A/D or LEFT/RIGHT: STEER    P: PAUSE",
            WINDOW_WIDTH / 2,
            75,
            ATARI_MUTED,
            14,
            anchor_x="center",
        )

    def draw_game_over(self):
        """Draw the game-over screen."""
        arcade.draw_lbwh_rectangle_filled(
            WINDOW_WIDTH / 2 - 260,
            WINDOW_HEIGHT / 2 - 130,
            520,
            280,
            ATARI_PANEL,
        )
        arcade.draw_text(
            "GAME OVER",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 100,
            ATARI_RED,
            48,
            anchor_x="center",
        )
        arcade.draw_text(
            f"Points: {self.score}",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 25,
            ATARI_WHITE,
            24,
            anchor_x="center",
        )
        arcade.draw_text(
            "Press ENTER to return to the menu",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 35,
            ATARI_WHITE,
            20,
            anchor_x="center",
        )
        arcade.draw_text(
            "Press ESC to return to the menu",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 75,
            ATARI_MUTED,
            16,
            anchor_x="center",
        )

    def draw_name_entry(self):
        """Draw the initials-entry screen for a qualifying score."""
        arcade.draw_lbwh_rectangle_filled(
            WINDOW_WIDTH / 2 - 300,
            WINDOW_HEIGHT / 2 - 150,
            600,
            300,
            ATARI_PANEL,
        )
        arcade.draw_text(
            "NEW HIGH SCORE!",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 80,
            ATARI_YELLOW,
            36,
            anchor_x="center",
        )
        arcade.draw_text(
            f"POINTS: {self.score}",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 30,
            ATARI_WHITE,
            22,
            anchor_x="center",
        )
        arcade.draw_text(
            f"{self.initials:<3}",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 35,
            ATARI_WHITE,
            34,
            anchor_x="center",
        )
        arcade.draw_text(
            "TYPE 3 LETTERS    ENTER: CONFIRM",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 85,
            ATARI_MUTED,
            16,
            anchor_x="center",
        )

    def draw_countdown(self):
        """Draw the start countdown over the game view."""
        number = max(1, math.ceil(self.countdown_timer))
        arcade.draw_text(
            str(number),
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2,
            ATARI_WHITE,
            64,
            anchor_x="center",
        )

    def draw_paused(self):
        """Draw the pause overlay."""
        arcade.draw_text(
            "PAUSED",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 + 30,
            ATARI_WHITE,
            42,
            anchor_x="center",
        )
        arcade.draw_text(
            "Press P to continue",
            WINDOW_WIDTH / 2,
            WINDOW_HEIGHT / 2 - 30,
            ATARI_WHITE,
            20,
            anchor_x="center",
        )

    def on_draw(self):
        """Render the screen."""

        # The clear method should always be called at the start of on_draw.
        # It clears the whole screen to whatever the background color is
        # set to. This ensures that you have a clean slate for drawing each
        # frame of the game.
        self.clear()

        if self.game_state == MENU:
            self.draw_menu()
            return

        if self.game_state == GAME_OVER:
            self.draw_game_over()
            return

        if self.game_state == NAME_ENTRY:
            self.draw_name_entry()
            return

        self.camera.use()
        self.wall_list.draw()
        self.shield_list.draw()
        self.energy_cell_parts.draw()
        self.coin_list.draw()
        self.player_list.draw()

        if self.shield_active:
            self.draw_shield()

        if self.game_state == EXPLODING:
            self.draw_explosion()

        self.gui_camera.use()
        arcade.draw_lbwh_rectangle_filled(
            10,
            WINDOW_HEIGHT - 112,
            220,
            105,
            ATARI_PANEL,
        )
        self.score_text.draw()
        self.speed_text.draw()
        self.combo_text.draw()

        if self.game_state == COUNTDOWN:
            self.draw_countdown()
        elif self.game_state == PAUSED:
            self.draw_paused()

    def on_key_press(self, key, modifiers):
        """Called whenever a key is pressed."""

        if self.game_state == MENU and key == arcade.key.ENTER:
            self.setup()
            return

        if self.game_state == GAME_OVER:
            if key == arcade.key.ENTER:
                self.game_state = MENU
            elif key == arcade.key.ESCAPE:
                self.game_state = MENU
            return

        if self.game_state == NAME_ENTRY:
            if key == arcade.key.BACKSPACE:
                self.initials = self.initials[:-1]
            elif key == arcade.key.ENTER and len(self.initials) == 3:
                self.submit_high_score()
            return

        if key == arcade.key.P:
            if self.game_state == PLAYING:
                self.game_state = PAUSED
            elif self.game_state == PAUSED:
                self.game_state = PLAYING
            return

        if self.game_state != PLAYING:
            return

        # Temporary test shortcut; this will be replaced by crash detection.
        if key == arcade.key.G:
            self.end_run()
            return

        if key == arcade.key.LEFT or key == arcade.key.A:
            self.turning_left = True

        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.turning_right = True

    def on_key_release(self, key, modifiers):
        """Called whenever a key is released."""

        if key == arcade.key.LEFT or key == arcade.key.A:
            self.turning_left = False

        elif key == arcade.key.RIGHT or key == arcade.key.D:
            self.turning_right = False

    def on_text(self, text):
        """Collect uppercase initials while entering a high score."""
        if self.game_state != NAME_ENTRY:
            return

        for character in text.upper():
            if character.isalpha() and len(self.initials) < 3:
                self.initials += character

    def submit_high_score(self):
        """Insert the current run into the top-ten board."""
        self.high_scores.append((self.initials, self.score))
        self.high_scores.sort(key=lambda entry: entry[1], reverse=True)
        self.high_scores = self.high_scores[:10]
        self.high_score = self.high_scores[0][1]
        self.initials = ""
        self.game_state = MENU

    def on_update(self, delta_time):
        """Movement and Game Logic"""

        self.elapsed_time += delta_time

        if self.game_state == COUNTDOWN:
            self.countdown_timer -= delta_time
            if self.countdown_timer <= 0:
                self.game_state = PLAYING
            return

        if self.game_state == EXPLODING:
            self.explosion_timer -= delta_time
            self.shake_timer -= delta_time

            if self.explosion_timer <= 0:
                if self.score_qualifies():
                    self.initials = ""
                    self.game_state = NAME_ENTRY
                else:
                    self.game_state = GAME_OVER
                self.camera.position = self.player_sprite.position
                return

            if self.shake_timer > 0:
                shake_x = random.uniform(-10, 10)
                shake_y = random.uniform(-10, 10)
                self.camera.position = (
                    self.explosion_position[0] + shake_x,
                    self.explosion_position[1] + shake_y,
                )
            return

        if self.game_state == PAUSED:
            return

        if self.game_state != PLAYING:
            return

        if self.turning_left:
            self.heading_angle += self.turn_rate * delta_time

        if self.turning_right:
            self.heading_angle -= self.turn_rate * delta_time

        # Keep the speeder moving generally forward. This prevents it from
        # turning backward while still allowing left, right, and diagonals.
        self.heading_angle = max(0, min(180, self.heading_angle))

        radians = math.radians(self.heading_angle)

        if self.wall_bump_timer > 0:
            self.wall_bump_timer -= delta_time

        if self.wall_bump_reverse_timer > 0:
            self.wall_bump_reverse_timer -= delta_time

        movement_speed = self.forward_speed
        if self.wall_bump_reverse_timer > 0:
            # Negative movement follows the current heading backward.
            movement_speed *= -WALL_BUMP_REVERSE_SPEED_FACTOR
        elif self.wall_bump_timer > 0:
            movement_speed *= WALL_BUMP_SPEED_FACTOR

        self.player_sprite.center_x += (
            math.cos(radians) * movement_speed
        )

        self.player_sprite.center_y += (
            math.sin(radians) * movement_speed
        )

        self.update_player_visuals()

        wall_collisions = arcade.check_for_collision_with_list(
            self.player_sprite,
            self.canyon_collision_list,
        )

        if wall_collisions:
            if self.shield_active:
                # Start a smooth reverse movement so the speeder can escape
                # corners without an abrupt visual teleport.
                if (
                    self.wall_bump_reverse_timer <= 0
                    and self.wall_bump_timer <= 0
                ):
                    self.wall_bump_reverse_timer = WALL_BUMP_REVERSE_TIME
                    self.wall_bump_timer = WALL_BUMP_SLOW_TIME
                return

            self.end_run()
            return

        collisions = arcade.check_for_collision_with_list(
            self.player_sprite,
            self.collision_list,
        )


        if (
            collisions
            and not self.shield_active
            and self.shield_break_timer <= 0
        ):
            self.end_run()
            return

        if collisions and self.shield_active:
            # The shield breaks on impact, but the speeder can pass through
            # the obstacle before normal collisions return.
            self.shield_active = False
            self.shield_timer = 0
            self.shield_break_timer = SHIELD_BREAK_GRACE

        collected_coins = arcade.check_for_collision_with_list(
            self.player_sprite,
            self.coin_collision_list,
        )

        for coin_collision in collected_coins:
            coin_collision.remove_from_sprite_lists()
            coin_collision.visual_sprite.remove_from_sprite_lists()
            for cap in coin_collision.energy_parts:
                cap.remove_from_sprite_lists()
            self.combo_count += 1
            self.combo_timer = COMBO_TIMEOUT
            self.score += self.combo_count
            self.forward_speed = min(
                MAX_SPEED,
                self.forward_speed + 0.5
            )
            self.score_text.text = f"Points: {self.score}"
            self.combo_text.text = f"Combo x{self.combo_count}!"
            arcade.play_sound(self.coin_sound)

        collected_shields = arcade.check_for_collision_with_list(
            self.player_sprite,
            self.shield_collision_list,
        )

        for shield_collision in collected_shields:
            shield_collision.remove_from_sprite_lists()
            shield_collision.visual_sprite.remove_from_sprite_lists()
            self.shield_active = True
            self.shield_timer = SHIELD_DURATION

        if self.shield_active:
            self.shield_timer -= delta_time
            if self.shield_timer <= 0:
                self.shield_active = False

        if self.shield_break_timer > 0:
            self.shield_break_timer -= delta_time

        if self.combo_timer > 0:
            self.combo_timer -= delta_time
            if self.combo_timer <= 0:
                self.combo_count = 0
                self.combo_text.text = ""

        self.speed_text.text = f"Speed: {self.forward_speed:.1f}"

        while self.player_sprite.center_y + 1200 > self.next_section_y:
            section = self.spawn_section(self.next_section_y)
            self.generated_sections.append(section)
            self.next_section_y += self.section_spacing
        self.remove_old_sections()
        self.camera.position = self.player_sprite.position

    def remove_old_sections(self):
        """Remove sections that are far behind the player."""

        sections_to_remove = []

        for section in self.generated_sections:
            if self.player_sprite.center_y - section["y"] > 700:
                sections_to_remove.append(section)

        for section in sections_to_remove:
            for sprite in section["walls"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["collisions"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["debris"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["coins"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["coin_parts"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["coin_collisions"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["shields"]:
                sprite.remove_from_sprite_lists()

            for sprite in section["shield_collisions"]:
                sprite.remove_from_sprite_lists()

            self.generated_sections.remove(section)

    def end_run(self):
        """Switch to the game-over screen and update the high score."""
        if self.game_state != PLAYING:
            return

        self.explosion_position = self.player_sprite.position
        self.explosion_timer = EXPLOSION_DURATION
        self.shake_timer = SHAKE_DURATION
        self.player_sprite.visible = False
        for part, _, _ in self.player_parts:
            part.visible = False
        arcade.play_sound(self.crash_sound)
        self.game_state = EXPLODING

    def score_qualifies(self):
        """Return whether the current score belongs on the top-ten board."""
        if self.score <= 0:
            return False
        return len(self.high_scores) < 10 or self.score > self.high_scores[-1][1]

    def draw_explosion(self):
        """Draw a short expanding explosion over the crashed speeder."""
        progress = 1 - (self.explosion_timer / EXPLOSION_DURATION)
        radius = 35 + progress * 100

        arcade.draw_circle_filled(
            self.explosion_position[0],
            self.explosion_position[1],
            radius,
            ATARI_ORANGE,
        )
        arcade.draw_circle_filled(
            self.explosion_position[0],
            self.explosion_position[1],
            radius * 0.55,
            ATARI_YELLOW,
        )

    def draw_shield(self):
        """Draw the active shield around the speeder."""
        arcade.draw_circle_outline(
            self.player_sprite.center_x,
            self.player_sprite.center_y,
            38,
            ATARI_GREEN,
            4,
        )

def main():
    """Main function"""
    window = GameView()
    window.setup()
    window.game_state = MENU
    arcade.run()

if __name__ == "__main__":
    main()
