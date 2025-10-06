import sys
import random
from PyQt5.QtWidgets import QApplication, QMainWindow, QWidget
from PyQt5.QtCore import Qt, QTimer, QRectF, QPointF
from PyQt5.QtGui import QPainter, QColor, QPen, QBrush, QPolygonF, QFont

class SpaceShooter(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Space Shooter")
        self.setGeometry(100, 100, 800, 600)
        self.setStyleSheet("background-color: #000;")
        
        self.game_widget = GameWidget()
        self.setCentralWidget(self.game_widget)
        
    def keyPressEvent(self, event):
        self.game_widget.keyPressEvent(event)
    
    def keyReleaseEvent(self, event):
        self.game_widget.keyReleaseEvent(event)

class GameWidget(QWidget):
    def __init__(self):
        super().__init__()
        
        # Game state
        self.player_x = 400
        self.player_y = 500
        self.player_speed = 5
        self.bullets = []
        self.enemies = []
        self.stars = []
        self.score = 0
        self.game_over = False
        
        # Controls
        self.keys = set()
        
        # Generate stars
        for _ in range(100):
            self.stars.append({
                'x': random.randint(0, 800),
                'y': random.randint(0, 600),
                'speed': random.uniform(0.5, 2)
            })
        
        # Timers
        self.game_timer = QTimer()
        self.game_timer.timeout.connect(self.update_game)
        self.game_timer.start(16)  # ~60 FPS
        
        self.enemy_timer = QTimer()
        self.enemy_timer.timeout.connect(self.spawn_enemy)
        self.enemy_timer.start(1500)
        
        self.setFocusPolicy(Qt.StrongFocus)
    
    def keyPressEvent(self, event):
        if event.key() == Qt.Key_R and self.game_over:
            self.reset_game()
        self.keys.add(event.key())
    
    def keyReleaseEvent(self, event):
        self.keys.discard(event.key())
    
    def reset_game(self):
        self.player_x = 400
        self.player_y = 500
        self.bullets = []
        self.enemies = []
        self.score = 0
        self.game_over = False
        self.enemy_timer.start(1500)
    
    def spawn_enemy(self):
        if not self.game_over:
            self.enemies.append({
                'x': random.randint(20, 780),
                'y': -30,
                'speed': random.uniform(1.5, 3.5)
            })
    
    def update_game(self):
        if self.game_over:
            return
        
        # Player movement
        if Qt.Key_Left in self.keys or Qt.Key_A in self.keys:
            self.player_x = max(20, self.player_x - self.player_speed)
        if Qt.Key_Right in self.keys or Qt.Key_D in self.keys:
            self.player_x = min(780, self.player_x + self.player_speed)
        if Qt.Key_Up in self.keys or Qt.Key_W in self.keys:
            self.player_y = max(20, self.player_y - self.player_speed)
        if Qt.Key_Down in self.keys or Qt.Key_S in self.keys:
            self.player_y = min(580, self.player_y + self.player_speed)
        
        # Shooting
        if Qt.Key_Space in self.keys:
            if len(self.bullets) < 15:
                self.bullets.append({
                    'x': self.player_x,
                    'y': self.player_y - 20,
                    'speed': 7
                })
        
        # Update stars
        for star in self.stars:
            star['y'] += star['speed']
            if star['y'] > 600:
                star['y'] = 0
                star['x'] = random.randint(0, 800)
        
        # Update bullets
        for bullet in self.bullets[:]:
            bullet['y'] -= bullet['speed']
            if bullet['y'] < 0:
                self.bullets.remove(bullet)
        
        # Update enemies
        for enemy in self.enemies[:]:
            enemy['y'] += enemy['speed']
            if enemy['y'] > 600:
                self.enemies.remove(enemy)
                self.game_over = True
                self.enemy_timer.stop()
        
        # Collision detection
        for bullet in self.bullets[:]:
            for enemy in self.enemies[:]:
                dx = bullet['x'] - enemy['x']
                dy = bullet['y'] - enemy['y']
                if dx*dx + dy*dy < 400:  # 20^2
                    if bullet in self.bullets:
                        self.bullets.remove(bullet)
                    if enemy in self.enemies:
                        self.enemies.remove(enemy)
                    self.score += 10
                    break
        
        # Player-enemy collision
        for enemy in self.enemies:
            dx = self.player_x - enemy['x']
            dy = self.player_y - enemy['y']
            if dx*dx + dy*dy < 625:  # 25^2
                self.game_over = True
                self.enemy_timer.stop()
        
        self.update()
    
    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)
        
        # Draw stars
        painter.setPen(Qt.NoPen)
        for star in self.stars:
            brightness = int(star['speed'] * 127)
            painter.setBrush(QColor(brightness, brightness, brightness))
            painter.drawEllipse(QPointF(star['x'], star['y']), 1, 1)
        
        if not self.game_over:
            # Draw player
            painter.setBrush(QColor(100, 200, 255))
            player_shape = QPolygonF([
                QPointF(self.player_x, self.player_y - 15),
                QPointF(self.player_x - 15, self.player_y + 15),
                QPointF(self.player_x + 15, self.player_y + 15)
            ])
            painter.drawPolygon(player_shape)
            
            # Draw bullets
            painter.setBrush(QColor(255, 255, 100))
            for bullet in self.bullets:
                painter.drawEllipse(QPointF(bullet['x'], bullet['y']), 3, 8)
            
            # Draw enemies
            painter.setBrush(QColor(255, 80, 80))
            for enemy in self.enemies:
                painter.drawEllipse(QPointF(enemy['x'], enemy['y']), 15, 15)
            
            # Draw score
            painter.setPen(QColor(255, 255, 255))
            painter.setFont(QFont('Arial', 20))
            painter.drawText(10, 30, f"Score: {self.score}")
        else:
            # Game over screen
            painter.setPen(QColor(255, 100, 100))
            painter.setFont(QFont('Arial', 48, QFont.Bold))
            painter.drawText(QRectF(0, 200, 800, 60), Qt.AlignCenter, "GAME OVER")
            
            painter.setPen(QColor(255, 255, 255))
            painter.setFont(QFont('Arial', 24))
            painter.drawText(QRectF(0, 270, 800, 40), Qt.AlignCenter, f"Final Score: {self.score}")
            painter.drawText(QRectF(0, 320, 800, 40), Qt.AlignCenter, "Press R to Restart")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = SpaceShooter()
    window.show()
    sys.exit(app.exec_())
