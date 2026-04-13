import pygame
import sys
import sqlite3
import os
from datetime import datetime
from game import Game
from colors import Colors


pygame.init()

# Initialisierung der Schriftarten
assets_font_path = os.path.join('assets', 'fonts', 'FSUntitled-Medium500.otf')
title_font = pygame.font.Font(assets_font_path, 50)
big_title_font = pygame.font.Font(assets_font_path, 110)
input_font = pygame.font.Font(assets_font_path, 40)
table_font = pygame.font.Font(assets_font_path, 30)
set_font = pygame.font.Font(assets_font_path, 20)

# Bildschirmgröße
screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
info = pygame.display.Info()  # Bildschirminformationen abrufen
screen_width, screen_height = info.current_w, info.current_h
window_width, window_height = screen_width, screen_height
pygame.display.update()

logo_image = pygame.image.load('assets/Logo.png').convert()
logo_image = pygame.transform.smoothscale(logo_image, (400, 150))
logo_rect = logo_image.get_rect(topright=(window_width - 10, 10))
# QR Code anzeigen
qr_image = pygame.image.load('assets/QR-Code Homepage.png').convert()
qr_image = pygame.transform.smoothscale(qr_image, (300, 300))  # Optional: Skalierung des QR-Codes
qr_rect = qr_image.get_rect(bottomright=(window_width - 10, window_height - 10))

pygame.display.set_caption("Stapelprofi")
clock = pygame.time.Clock()

# Farben
background_color = Colors.dark_blue
button_color = Colors.light_blue
text_color = Colors.white
grid_border_color = Colors.white

# Spielzustände
START_SCREEN = "start_screen"
GAME_RUNNING = "game_running"
GAME_OVER = "game_over"
current_state = START_SCREEN

# Gitter-Mitte berechnen
grid_margin_x = (window_width - 300) // 2  # Zentriert Gitter horizontal
grid_margin_y = (window_height - 450) // 2  # Zentriert Gitter vertikal

# Eingabefeld und Button
input_rect = pygame.Rect(window_width // 2 - 150, window_height // 2, 300, 50)  # Eingabefeld
button_rect = pygame.Rect(window_width // 2 - 100, window_height // 2 + 100, 200, 60)  # Start-Button

user_text = ""  # Benutzertext aus dem Eingabefeld
game = Game(user_name="", score=0)  # Spieleobjekt mit Benutzername-Initialisierung

# Timer für automatische Blockbewegung
GAME_UPDATE = pygame.USEREVENT
timer_interval = 600  # Startgeschwindigkeit (1000ms = 1 Sekunde)
pygame.time.set_timer(GAME_UPDATE, timer_interval)  # Initialer Timer


def update_game_speed(current_score):
    """
    Erhöht die Spielgeschwindigkeit basierend auf dem aktuellen Score.
    Alle 200 Punkte wird das Spiel schneller.
    """
    global timer_interval
    # Berechnung: Alle 200 Punkte um 100ms schneller
    new_timer_interval = 600 - (current_score // 200) * 100

    # Mindestgeschwindigkeit (keine Intervalle kleiner als 200ms)
    if new_timer_interval < 200:
        new_timer_interval = 200

    if new_timer_interval != timer_interval:  # Geschwindigkeit nur ändern, wenn sie neu ist.
        timer_interval = new_timer_interval
        pygame.time.set_timer(GAME_UPDATE, timer_interval)  # Timer neu setzen


# SQLite-Datenbank einrichten
def initialize_database():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    # Tabelle erstellen (falls sie nicht existiert)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS highscores (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            score INTEGER NOT NULL,
            date_time TEXT
        )
    """)
    conn.commit()
    conn.close()
    add_datetime_column()  # `date_time`-Spalte hinzufügen, falls sie fehlt


# Spalte "date_time" zur Tabelle hinzufügen (falls noch nicht existiert)
def add_datetime_column():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    try:
        cursor.execute("""
            ALTER TABLE highscores ADD COLUMN date_time TEXT
        """)  # Fügt das neue Feld "date_time" hinzu
        conn.commit()
    except sqlite3.OperationalError:
        # Fehler wird ignoriert, wenn die Spalte bereits existiert
        print("Spalte `date_time` existiert bereits.")
    finally:
        conn.close()


# Highscore speichern (mit Datum und Uhrzeit)
def save_highscore(name, score):
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    current_datetime = datetime.now().strftime("%Y-%m-%d %H:%M:%S")  # Format: YYYY-MM-DD HH:MM:SS
    cursor.execute("""
        INSERT INTO highscores (name, score, date_time)
        VALUES (?, ?, ?)
    """, (name, score, current_datetime))
    conn.commit()
    conn.close()


# Highscores abrufen
def get_highscores():
    conn = sqlite3.connect("scores.db")
    cursor = conn.cursor()
    cursor.execute("""
        SELECT name, score FROM highscores
        ORDER BY score DESC
        LIMIT 10
    """)
    rows = cursor.fetchall()
    conn.close()
    return rows


# Datenbank initialisieren
initialize_database()

while True:
    mouse_pos = pygame.mouse.get_pos()
    if current_state == START_SCREEN and game.game_over:  # Sicherstellen, dass game_over zurückgesetzt wird
        game.reset()
        game.game_over = False
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        # Ereignisse auf dem Startbildschirm
        if current_state == START_SCREEN:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_BACKSPACE:
                    user_text = user_text[:-1]  # Entferne das letzte Zeichen
                elif len(user_text) < 20 and event.unicode.isprintable():
                    user_text += event.unicode  # Neuen Text hinzufügen

            # Überprüfen, ob die Maus geklickt wurde
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if button_rect.collidepoint(mouse_pos):  # Klick auf den Start-Button
                    if user_text.strip():  # Benutzername ist nicht leer
                        user_name = user_text.strip()[:20]  # Benutzername zuschneiden
                        game.user_name = user_name  # Benutzername direkt zuweisen
                        game.reset()  # Spiel- und Gitterzustand zurücksetzen
                        current_state = GAME_RUNNING  # Zum Spiel-Bildschirm wechseln
                        game.reset()  # Spiel- und Gitterzustand zurücksetzen
                        game.game_over = False  # Überschreibe sicherheitshalber den Zustand
                        current_state = GAME_RUNNING  # Zum Spiel-Bildschirm wechseln
        # Ereignisse während des Spiels
        elif current_state == GAME_RUNNING:
            if event.type == GAME_UPDATE and not game.game_over:
                if game.check_game_over():  # Existierende Logik für Game Over-Checks einfügen
                    game.game_over = True
                game.move_down()
                # Update der Spielgeschwindigkeit basierend auf dem Score
                update_game_speed(game.score)

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and game.game_over:
                    current_state = START_SCREEN  # Zurück zum Startbildschirm
                elif event.key == pygame.K_LEFT and not game.game_over:
                    game.move_left()
                elif event.key == pygame.K_RIGHT and not game.game_over:
                    game.move_right()
                elif event.key == pygame.K_DOWN and not game.game_over:
                    game.move_down()
                elif event.key == pygame.K_UP and not game.game_over or pygame.K_SPACE and not game.game_over:
                    game.rotate()

            if game.game_over and game.user_name:
                save_highscore(game.user_name or "Unbekannt", game.score)  # Score speichern
                current_state = GAME_OVER  # Wechsel zu `GAME_OVER`
        # Ereignisse im Game-Over-Zustand
        elif current_state == GAME_OVER:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                current_state = START_SCREEN  # Zurück zum Startbildschirm
                user_text = ""  # Benutzername zurücksetzen
                game.reset()  # Spielvariablen zurücksetzen, wenn Restart
                game.game_over = False
                game.reset()  # Spiel zurücksetzen

    # Startbildschirm zeichnen
    if current_state == START_SCREEN:
        screen.fill(background_color)

        # Eingabefeld zeichnenclass Position:
        pygame.draw.rect(screen, Colors.light_blue, input_rect)
        text_surface = input_font.render(user_text, True, text_color)
        screen.blit(text_surface, (
            input_rect.centerx - text_surface.get_width() // 2, input_rect.centery - text_surface.get_height() // 2))

        # Start-Button zeichnen
        pygame.draw.rect(screen, button_color, button_rect)
        start_text = title_font.render("Start", True, text_color)
        screen.blit(start_text, (
            button_rect.centerx - start_text.get_width() // 2, button_rect.centery - start_text.get_height() // 2))

        # Überschrift anzeigen
        title_surface = big_title_font.render("Let's play Stapelprofi", True, text_color)
        screen.blit(title_surface, (input_rect.centerx - title_surface.get_width() // 2, input_rect.top - 320))
        company_surface = title_font.render("Enter company name / Firmennamen eingeben", True, text_color)
        screen.blit(company_surface, (input_rect.centerx - title_surface.get_width() // 2, input_rect.top - 120))

        #Anleitung anzeigen
        pygame.draw.rect(screen, Colors.white, (grid_margin_x - 780, grid_margin_y + 400, 400, 150), 3)
        screen.blit(title_font.render("Anleitung", True, Colors.white), (grid_margin_x - 680, grid_margin_y + 340))
        screen.blit(set_font.render("Pfeil hoch oder Leertaste = Block drehen", True, Colors.white), (grid_margin_x - 750, grid_margin_y + 420))
        screen.blit(set_font.render("Pfeil Links / Rechts = Block bewegen", True, Colors.white), (grid_margin_x - 740, grid_margin_y + 460))
        screen.blit(set_font.render("Pfeil unten = Block eine Reihe fallen lassen", True, Colors.white), (grid_margin_x - 760, grid_margin_y + 500))


    # Spielbildschirm zeichnen
    elif current_state == GAME_RUNNING:
        screen.fill(background_color)

        # Score und Next Block Text
        score_surface = title_font.render("Score: ", True, Colors.white)
        next_surface = title_font.render("Next: ", True, Colors.white)
        score_value_surface = title_font.render(str(game.score), True, Colors.white)

        # Textplatzierung

        screen.blit(score_surface, (grid_margin_x + 320, grid_margin_y - 20))
        screen.blit(next_surface, (grid_margin_x + 320, grid_margin_y + 130))

        # Rechtecke für Score und Next Block
        score_rect = pygame.Rect(grid_margin_x + 320, grid_margin_y + 30, 170, 60)  # Bereich für Score
        next_rect = pygame.Rect(grid_margin_x + 320, grid_margin_y + 190, 170, 180)  # Bereich für nächsten Block

        # Rahmen um Score
        pygame.draw.rect(screen, Colors.white, score_rect, 2)  # Weißer Rahmen mit Dicke 2
        screen.blit(score_value_surface, score_value_surface.get_rect(center=score_rect.center))

        # Rahmen um den nächsten Block
        pygame.draw.rect(screen, Colors.white, next_rect, 2)  # Weißer Rahmen mit Dicke 2
        # Gitterrahmen zeichnen
        game.draw(screen, grid_margin_x, grid_margin_y)  # Das Gitter und Blöcke vom Game zeichnen
        pygame.draw.rect(screen, Colors.white, (grid_margin_x, grid_margin_y, 300, 450), 3)


    # Highscores links anzeigen
    highscores = get_highscores()  # Aktualisiert mit Datum und Uhrzeit
    x_offset = 50
    y_offset = 100
    highscore_rect = pygame.Rect(x_offset - 20, y_offset - 20, 400, 500)
    #highscore_rect = pygame.Rect(x_offset - 20, y_offset - 20, 400, 500)
    pygame.draw.rect(screen, Colors.dark_blue, highscore_rect)  # Highscore-Kasten ohne abgerundete Ecken
    pygame.draw.rect(screen, Colors.white, highscore_rect, width=2)  # Rahmen für Highscore-Kasten
    screen.blit(title_font.render("Highscores", True, Colors.white), (x_offset + 50, y_offset))

    for idx, (name, score) in enumerate(highscores, start=1):
        text = f"{idx}. {name}: {score}"
        text_surface = table_font.render(text, True, Colors.white)
        screen.blit(text_surface, (x_offset + 20, y_offset + 40 + idx * 40))

    #text = "Highscore : 2400"
    #text_surface = table_font.render(text, True, Colors.white)
    #screen.blit(text_surface, (x_offset + 20, y_offset + 27))



    # Game-Over-Bildschirm zeichnen
    if current_state == GAME_OVER:
        screen.fill(background_color)
        game_over_surface = title_font.render("GAME OVER", True, Colors.white)
        restart_surface = input_font.render("Drücke ESC, um zum Start zurückzukehren", True, Colors.white)
        user_name_surface = input_font.render(f"Spieler: {user_text.strip() or 'Unbekannt'}", True, Colors.white)
        highscore_title_surface = title_font.render("Punktzahl", True, Colors.white)
        score_surface = title_font.render(f"Punkte: {game.score}", True, Colors.white)

        screen.blit(game_over_surface, game_over_surface.get_rect(center=(window_width // 2, window_height // 2 - 200)))
        screen.blit(restart_surface, restart_surface.get_rect(center=(window_width // 2, window_height // 2 + 250)))
        user_name_rect = pygame.Rect(window_width // 2 - 200, window_height // 2 - 90, 400, 70)
        score_rect = pygame.Rect(window_width // 2 - 200, window_height // 2 + 10, 400, 70)
        pygame.draw.rect(screen, Colors.light_blue, user_name_rect)
        pygame.draw.rect(screen, Colors.white, user_name_rect, width=2)
        screen.blit(user_name_surface, user_name_surface.get_rect(center=user_name_rect.center))
        pygame.draw.rect(screen, Colors.light_blue, score_rect)
        pygame.draw.rect(screen, Colors.white, score_rect, width=2)
        screen.blit(score_surface, score_surface.get_rect(center=score_rect.center))

    screen.blit(qr_image, qr_rect)
    screen.blit(logo_image, logo_rect)
    pygame.display.update()
    clock.tick(60)
