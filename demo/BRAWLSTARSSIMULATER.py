import pygame
import math
import random

# 初始化Pygame
pygame.init()

# 屏幕尺寸（扩大尺寸）
SCREEN_WIDTH = 1600
SCREEN_HEIGHT = 1000

# 创建屏幕
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("荒野乱斗模拟器")

# 加载玩家图片
try:
    player_image = pygame.image.load('玩家1.png').convert_alpha()
    ai_image = pygame.image.load('玩家2 .png').convert_alpha()
    
    # 调整图片大小，使其与游戏角色尺寸匹配
    PLAYER_IMAGE_SIZE = 80  # 可以根据需要调整图片大小
    player_image = pygame.transform.scale(player_image, (PLAYER_IMAGE_SIZE, PLAYER_IMAGE_SIZE))
    ai_image = pygame.transform.scale(ai_image, (PLAYER_IMAGE_SIZE, PLAYER_IMAGE_SIZE))
    
    # 设置一些图片特效（可选）
    # 为图片添加一些透明度，使其更好地融入游戏
    def apply_alpha_to_image(image, alpha=192):
        """调整图片的透明度"""
        temp = pygame.Surface((image.get_width(), image.get_height()), pygame.SRCALPHA)
        temp.fill((255, 255, 255, alpha))
        return temp
    
    # 如果需要可以取消注释以下代码来应用透明度
    # player_image = apply_alpha_to_image(player_image)
    # ai_image = apply_alpha_to_image(ai_image)
    
    print("成功加载玩家图片")
    USE_IMAGES = True
except pygame.error as e:
    print(f"无法加载图片: {e}")
    USE_IMAGES = False

# 游戏模式
GAME_MODE_MENU = 0  # 模式选择界面
GAME_MODE_PVE = 1   # 玩家对抗电脑
current_game_mode = GAME_MODE_MENU  # 默认显示模式选择界面

# 颜色定义
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
GREEN = (0, 255, 0)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
CYAN = (0, 255, 255)
BRIGHT_RED = (255, 50, 50)
BRIGHT_BLUE = (50, 50, 255)

# 尝试使用系统字体
try:
    # 尝试加载微软雅黑字体（适用于Windows）
    game_font = pygame.font.SysFont("microsoftyahei", 40)
    large_font = pygame.font.SysFont("microsoftyahei", 54)
    title_font = pygame.font.SysFont("microsoftyahei", 80)
except:
    # 如果失败，使用默认字体并调大字号
    game_font = pygame.font.Font(None, 54)
    large_font = pygame.font.Font(None, 70)
    title_font = pygame.font.Font(None, 100)

# 角色类
class Brawler:
    def __init__(self, x, y, color, health=100, attack_damage=20, speed=10):  # 增加速度
        self.x = x
        self.y = y
        self.color = color
        self.radius = 40  # 增加角色大小
        self.speed = speed
        self.health = health
        self.max_health = health
        self.attack_damage = attack_damage
        self.attack_range = 160  # 增加攻击范围
        self.attack_cooldown = 0
        self.attack_cooldown_time = 30  # 攻击冷却时间（帧数）
        self.show_range = True  # 默认显示攻击范围
        
        # 设置玩家图像
        if USE_IMAGES:
            if color == RED:
                self.image = player_image
            else:
                self.image = ai_image
            # 获取图像矩形
            self.image_rect = self.image.get_rect()
            # 保存原始图像用于旋转
            self.original_image = self.image.copy()
            # 角色旋转角度
            self.rotation_angle = 0
            # 旋转速度
            self.rotation_speed = 0
        
        # 超级技能相关属性 - 简化
        self.super_charged = False
        self.super_charge = 0
        self.super_max_charge = 100
        self.super_charge_rate = 2.0  # 大幅增加自动充能速率
        self.super_heal_amount = 50
        self.super_damage = 30  # 增加伤害使效果更明显
        self.super_range = 250  # 增加范围
        self.super_cooldown = 0
        self.super_cooldown_time = 60  # 减少冷却时间
        self.super_effect_time = 0
        self.super_active = False  # 添加缺少的super_active属性
        self.super_particles = []
        
        # 启动时直接充满超级技能
        if color == RED or color == BLUE:  # 两种模式下，两个玩家都预充能
            self.super_charge = self.super_max_charge
            self.super_charged = True
        
        # 攻击动画特效
        self.attack_animation = False
        self.attack_animation_time = 0
        self.attack_animation_max_time = 15  # 攻击动画持续15帧
        self.attack_particles = []
        self.hit_effects = []

    def move(self, dx, dy):
        # 计算新位置
        self.x += dx * self.speed
        self.y += dy * self.speed
        
        # 确保角色不会移出屏幕
        if self.x < self.radius:
            self.x = self.radius
        if self.x > SCREEN_WIDTH - self.radius:
            self.x = SCREEN_WIDTH - self.radius
        if self.y < self.radius:
            self.y = self.radius
        if self.y > SCREEN_HEIGHT - self.radius:
            self.y = SCREEN_HEIGHT - self.radius
            
        # 如果使用图片，更新图片矩形的位置
        if USE_IMAGES:
            self.image_rect.center = (self.x, self.y)

    def attack(self, target):
        if self.attack_cooldown <= 0:
            distance = math.sqrt((self.x - target.x)**2 + (self.y - target.y)**2)
            if distance <= self.attack_range:
                # 启动攻击动画
                self.attack_animation = True
                self.attack_animation_time = self.attack_animation_max_time
                
                # 如果使用图片，添加旋转效果
                if USE_IMAGES:
                    # 设置旋转速度，使图片快速旋转一圈
                    self.rotation_speed = 360 / self.attack_animation_max_time
                
                # 创建攻击粒子效果
                self.create_attack_particles(target)
                
                # 伤害目标
                target.health -= self.attack_damage
                if target.health < 0:
                    target.health = 0
                self.attack_cooldown = self.attack_cooldown_time
                
                # 创建命中特效
                self.create_hit_effect(target)
                
                # 攻击命中增加超级技能充能
                self.super_charge += 25  # 大幅增加每次攻击的充能量
                if self.super_charge >= self.super_max_charge:
                    self.super_charge = self.super_max_charge
                    self.super_charged = True
                    print(f"[{self.color == RED and '玩家' or 'AI'}] 超级技能已充满！可以使用了！")
                    
                return True
        return False
    
    def create_attack_particles(self, target):
        # 清空旧的攻击粒子
        self.attack_particles = []
        
        # 计算攻击方向
        dx = target.x - self.x
        dy = target.y - self.y
        distance = max(1, math.sqrt(dx*dx + dy*dy))
        dx = dx / distance
        dy = dy / distance
        
        # 创建攻击粒子
        for _ in range(10):
            offset_angle = random.uniform(-0.3, 0.3)  # 稍微的角度偏移
            rot_dx = dx * math.cos(offset_angle) - dy * math.sin(offset_angle)
            rot_dy = dx * math.sin(offset_angle) + dy * math.cos(offset_angle)
            
            speed = random.uniform(10, 15)
            size = random.randint(5, 12)
            lifetime = random.randint(10, 20)
            
            if self.color == RED:
                color = BRIGHT_RED
            else:
                color = BRIGHT_BLUE
                
            self.attack_particles.append({
                'x': self.x + rot_dx * self.radius,  # 从角色边缘发射
                'y': self.y + rot_dy * self.radius,
                'dx': rot_dx * speed,
                'dy': rot_dy * speed,
                'size': size,
                'lifetime': lifetime,
                'color': color
            })
    
    def create_hit_effect(self, target):
        # 创建命中特效
        for _ in range(15):
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(3, 8)
            size = random.randint(4, 10)
            lifetime = random.randint(10, 25)
            
            if self.color == RED:
                color = ORANGE
            else:
                color = CYAN
                
            self.hit_effects.append({
                'x': target.x,
                'y': target.y,
                'dx': math.cos(angle) * speed,
                'dy': math.sin(angle) * speed,
                'size': size,
                'lifetime': lifetime,
                'color': color
            })
    
    def update_attack_effects(self):
        # 更新攻击动画计时器
        if self.attack_animation:
            self.attack_animation_time -= 1
            if self.attack_animation_time <= 0:
                self.attack_animation = False
        
        # 更新攻击粒子
        for particle in self.attack_particles[:]:
            # 更新粒子位置
            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            
            # 更新粒子生命周期
            particle['lifetime'] -= 1
            
            # 缩小粒子尺寸
            particle['size'] = max(1, particle['size'] - 0.5)
            
            # 移除生命周期结束的粒子
            if particle['lifetime'] <= 0:
                self.attack_particles.remove(particle)
        
        # 更新命中特效
        for effect in self.hit_effects[:]:
            # 更新特效位置
            effect['x'] += effect['dx']
            effect['y'] += effect['dy']
            
            # 更新特效生命周期
            effect['lifetime'] -= 1
            
            # 移除生命周期结束的特效
            if effect['lifetime'] <= 0:
                self.hit_effects.remove(effect)
    
    def use_super(self, target):
        # 简化判断逻辑，只关注充能状态
        print(f"[{self.color == RED and '玩家' or 'AI'}] 尝试使用超级技能 - 充能状态: {self.super_charged}, 充能值: {self.super_charge}/{self.super_max_charge}")
        
        # 简化条件判断
        if self.super_charged:
            print(f"[{self.color == RED and '玩家' or 'AI'}] 超级技能释放成功!")
            
            # 如果使用图片，添加一个更强的旋转效果
            if USE_IMAGES:
                # 设置更快的旋转速度，超级技能旋转更快更多圈
                self.rotation_speed = 720 / self.super_cooldown_time
            
            # 创建更加壮观的超级技能粒子效果
            self.create_super_particles()
            
            # 治疗自己
            old_health = self.health
            self.health += self.super_heal_amount
            if self.health > self.max_health:
                self.health = self.max_health
            print(f"治疗效果: {old_health} -> {self.health} (+{self.health - old_health})")
            
            # 对敌人造成伤害
            distance = math.sqrt((self.x - target.x)**2 + (self.y - target.y)**2)
            if distance <= self.super_range:
                old_target_health = target.health
                target.health -= self.super_damage
                if target.health < 0:
                    target.health = 0
                print(f"敌人受到伤害: {old_target_health} -> {target.health} (-{old_target_health - target.health})")
                
                # 创建命中特效（更大更多）
                for _ in range(3):  # 创建3次命中特效，更壮观
                    self.create_hit_effect(target)
            else:
                print(f"敌人不在超级技能范围内! 距离: {distance}, 范围: {self.super_range}")
            
            # 重置超级技能状态
            self.super_charged = False
            self.super_charge = 0
            self.super_cooldown = self.super_cooldown_time
            self.super_active = True
            self.super_effect_time = 60
            
            return True
        else:
            print(f"[{self.color == RED and '玩家' or 'AI'}] 超级技能未充满! 当前充能: {self.super_charge}/{self.super_max_charge}")
            return False
    
    def create_super_particles(self):
        # 清空之前的粒子
        self.super_particles = []
        
        # 创建新的粒子效果 - 更多更壮观的粒子
        for _ in range(40):  # 增加粒子数量
            angle = random.uniform(0, 2 * math.pi)
            speed = random.uniform(2, 8)  # 增加随机性
            size = random.randint(4, 12)  # 增加粒子大小
            lifetime = random.randint(20, 60)  # 增加生命周期
            dx = math.cos(angle) * speed
            dy = math.sin(angle) * speed
            
            if self.color == BLUE:
                color = CYAN
            else:
                color = ORANGE
                
            self.super_particles.append({
                'x': self.x,
                'y': self.y,
                'dx': dx,
                'dy': dy,
                'size': size,
                'lifetime': lifetime,
                'color': color
            })
        
        # 添加环形冲击波粒子
        for angle in range(0, 360, 10):  # 每10度一个粒子
            rad = math.radians(angle)
            speed = random.uniform(4, 6)
            size = random.randint(6, 10)
            lifetime = random.randint(30, 50)
            dx = math.cos(rad) * speed
            dy = math.sin(rad) * speed
            
            if self.color == BLUE:
                color = CYAN
            else:
                color = ORANGE
                
            self.super_particles.append({
                'x': self.x,
                'y': self.y,
                'dx': dx,
                'dy': dy,
                'size': size,
                'lifetime': lifetime,
                'color': color,
                'type': 'wave'  # 标记为波浪粒子
            })

    def update_super_particles(self):
        for particle in self.super_particles[:]:
            # 更新粒子位置
            particle['x'] += particle['dx']
            particle['y'] += particle['dy']
            
            # 更新粒子生命周期
            particle['lifetime'] -= 1
            
            # 移除生命周期结束的粒子
            if particle['lifetime'] <= 0:
                self.super_particles.remove(particle)

    def update_super(self):
        # 自动充能超级技能
        if not self.super_charged and self.super_charge < self.super_max_charge:
            self.super_charge += self.super_charge_rate
            if self.super_charge >= self.super_max_charge:
                self.super_charge = self.super_max_charge
                self.super_charged = True
        
        # 更新超级技能冷却
        if self.super_cooldown > 0:
            self.super_cooldown -= 1
        
        # 更新超级效果时间
        if self.super_active:
            self.super_effect_time -= 1
            if self.super_effect_time <= 0:
                self.super_active = False
        
        # 更新图片旋转
        if USE_IMAGES and self.rotation_speed != 0:
            # 更新旋转角度
            self.rotation_angle = (self.rotation_angle + self.rotation_speed) % 360
            
            # 旋转图片
            self.image = pygame.transform.rotate(self.original_image, self.rotation_angle)
            # 更新图片矩形，保持中心不变
            old_center = self.image_rect.center
            self.image_rect = self.image.get_rect()
            self.image_rect.center = old_center
            
            # 逐渐减小旋转速度
            if self.attack_animation:
                # 攻击动画中保持旋转速度不变
                pass
            elif self.super_active:
                # 超级技能激活状态缓慢减小旋转速度
                self.rotation_speed *= 0.98
            else:
                # 其他情况快速减小旋转速度
                self.rotation_speed *= 0.9
            
            # 当旋转速度足够小时停止旋转
            if abs(self.rotation_speed) < 0.1:
                self.rotation_speed = 0
                # 重置图片为原始状态
                self.image = self.original_image.copy()
                self.image_rect = self.image.get_rect()
                self.image_rect.center = (self.x, self.y)
        
        # 更新粒子效果
        self.update_super_particles()
        
        # 更新攻击特效
        self.update_attack_effects()

    def distance_to(self, target):
        return math.sqrt((self.x - target.x)**2 + (self.y - target.y)**2)
    
    def draw(self, screen):
        # 绘制攻击范围（如果标志为True或者攻击冷却时间为0）
        if self.show_range:
            # 使用半透明的圆圈显示攻击范围
            range_surface = pygame.Surface((self.attack_range * 2, self.attack_range * 2), pygame.SRCALPHA)
            if self.color == RED:
                # 使用更明显的红色范围，带脉动效果
                alpha = 50 + 20 * math.sin(pygame.time.get_ticks() / 300)  # 脉动效果
                pygame.draw.circle(range_surface, (255, 0, 0, int(alpha)), (self.attack_range, self.attack_range), self.attack_range)
                # 绘制攻击范围边框
                pygame.draw.circle(range_surface, (255, 0, 0, 120), (self.attack_range, self.attack_range), self.attack_range, 2)
            else:
                # 使用更明显的蓝色范围，带脉动效果
                alpha = 50 + 20 * math.sin(pygame.time.get_ticks() / 300)  # 脉动效果
                pygame.draw.circle(range_surface, (0, 0, 255, int(alpha)), (self.attack_range, self.attack_range), self.attack_range)
                # 绘制攻击范围边框
                pygame.draw.circle(range_surface, (0, 0, 255, 120), (self.attack_range, self.attack_range), self.attack_range, 2)
            screen.blit(range_surface, (int(self.x) - self.attack_range, int(self.y) - self.attack_range))
            
            # 绘制超级技能范围（如果超级技能已充满）
            if self.super_charged:
                super_range_surface = pygame.Surface((self.super_range * 2, self.super_range * 2), pygame.SRCALPHA)
                if self.color == RED:
                    pygame.draw.circle(super_range_surface, (255, 165, 0, 30), (self.super_range, self.super_range), self.super_range)
                    pygame.draw.circle(super_range_surface, (255, 165, 0, 80), (self.super_range, self.super_range), self.super_range, 2)
                else:
                    pygame.draw.circle(super_range_surface, (0, 255, 255, 30), (self.super_range, self.super_range), self.super_range)
                    pygame.draw.circle(super_range_surface, (0, 255, 255, 80), (self.super_range, self.super_range), self.super_range, 2)
                screen.blit(super_range_surface, (int(self.x) - self.super_range, int(self.y) - self.super_range))
        
        # 绘制攻击粒子效果
        for particle in self.attack_particles:
            pygame.draw.circle(screen, particle['color'], 
                            (int(particle['x']), int(particle['y'])), 
                            int(particle['size']))
        
        # 绘制命中特效
        for effect in self.hit_effects:
            pygame.draw.circle(screen, effect['color'], 
                            (int(effect['x']), int(effect['y'])), 
                            int(effect['size']))
        
        # 绘制角色
        if USE_IMAGES:
            # 使用图片绘制角色
            self.image_rect.center = (int(self.x), int(self.y))
            screen.blit(self.image, self.image_rect)
        else:
            # 使用原来的圆形绘制角色
            pygame.draw.circle(screen, self.color, (int(self.x), int(self.y)), self.radius)
        
        # 如果在攻击动画中，绘制攻击特效
        if self.attack_animation:
            # 绘制角色周围的光环
            glow_radius = self.radius + 5
            glow_alpha = int(200 * (self.attack_animation_time / self.attack_animation_max_time))
            glow_surface = pygame.Surface((glow_radius * 2, glow_radius * 2), pygame.SRCALPHA)
            if self.color == RED:
                pygame.draw.circle(glow_surface, (255, 0, 0, glow_alpha), (glow_radius, glow_radius), glow_radius)
            else:
                pygame.draw.circle(glow_surface, (0, 0, 255, glow_alpha), (glow_radius, glow_radius), glow_radius)
            screen.blit(glow_surface, (int(self.x) - glow_radius, int(self.y) - glow_radius))
        
        # 如果超级技能激活，绘制发光效果
        if self.super_active:
            # 脉动发光效果
            glow_size = self.radius + 5 + 3 * math.sin(pygame.time.get_ticks() / 100)
            pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), int(glow_size), 3)
            
            # 增加额外的光环
            outer_glow = pygame.Surface((int(glow_size * 2.5), int(glow_size * 2.5)), pygame.SRCALPHA)
            if self.color == RED:
                pygame.draw.circle(outer_glow, (255, 165, 0, 50), (int(glow_size * 1.25), int(glow_size * 1.25)), int(glow_size * 1.2))
            else:
                pygame.draw.circle(outer_glow, (0, 255, 255, 50), (int(glow_size * 1.25), int(glow_size * 1.25)), int(glow_size * 1.2))
            screen.blit(outer_glow, (int(self.x - glow_size * 1.25), int(self.y - glow_size * 1.25)))
        
        # 绘制生命值条
        health_width = 60
        health_height = 10
        health_x = self.x - health_width // 2
        
        # 如果使用图片，调整生命值条的位置
        if USE_IMAGES:
            health_y = self.y - PLAYER_IMAGE_SIZE/2 - 15
        else:
            health_y = self.y - self.radius - 25
        
        # 绘制生命值背景
        pygame.draw.rect(screen, RED, (health_x, health_y, health_width, health_height))
        # 绘制当前生命值
        current_health_width = int(health_width * (self.health / self.max_health))
        pygame.draw.rect(screen, GREEN, (health_x, health_y, current_health_width, health_height))
        
        # 绘制超级技能充能条
        super_width = 60
        super_height = 6
        super_x = self.x - super_width // 2
        
        # 如果使用图片，调整超级技能条的位置
        if USE_IMAGES:
            super_y = self.y - PLAYER_IMAGE_SIZE/2 - 5
        else:
            super_y = self.y - self.radius - 15
        
        # 绘制超级技能充能背景
        pygame.draw.rect(screen, (100, 100, 100), (super_x, super_y, super_width, super_height))
        # 绘制当前超级技能充能
        current_super_width = int(super_width * (self.super_charge / self.super_max_charge))
        
        # 如果超级技能已充满，使用黄色
        if self.super_charged:
            super_color = YELLOW
        else:
            super_color = PURPLE
            
        pygame.draw.rect(screen, super_color, (super_x, super_y, current_super_width, super_height))
        
        # 绘制粒子效果
        for particle in self.super_particles:
            if 'type' in particle and particle['type'] == 'wave':
                # 波浪粒子绘制为更大的环
                pygame.draw.circle(screen, particle['color'], 
                                (int(particle['x']), int(particle['y'])), 
                                int(particle['size'] * 2), 2)  # 空心圆
            else:
                # 普通粒子
                pygame.draw.circle(screen, particle['color'], 
                                (int(particle['x']), int(particle['y'])), 
                                int(particle['size']))

class AI:
    def __init__(self, brawler, target):
        self.brawler = brawler
        self.target = target
        self.state = "chase"  # 初始状态：追击
        self.state_timer = 0
        self.decision_cooldown = 0

    def update(self):
        distance = self.brawler.distance_to(self.target)
        
        # 减少决策冷却时间
        if self.decision_cooldown > 0:
            self.decision_cooldown -= 1
        
        # 根据距离和当前状态做出决策
        if self.state == "chase":
            self._chase_behavior()
            
            # 如果距离足够近，尝试攻击或改变状态
            if distance <= self.brawler.attack_range:
                if random.random() < 0.7:  # 70%的概率攻击
                    self.brawler.attack(self.target)
                
                # 随机决定是否后退
                if random.random() < 0.3 and self.decision_cooldown <= 0:
                    self.state = "retreat"
                    self.state_timer = random.randint(30, 60)  # 后退0.5-1秒
                    self.decision_cooldown = 90  # 1.5秒内不改变决策
        
        elif self.state == "retreat":
            self._retreat_behavior()
            
            # 后退一段时间后返回追击状态
            self.state_timer -= 1
            if self.state_timer <= 0 or distance > 300:
                self.state = "chase"
                self.decision_cooldown = 60  # 1秒内不改变决策
        
        # 使用超级技能的决策
        if self.brawler.super_charged and random.random() < 0.05 and self.brawler.health < 0.7 * self.brawler.max_health:
            self.brawler.use_super(self.target)
        
        # 更新超级技能状态
        self.brawler.update_super()
    
    def _chase_behavior(self):
        # 计算朝向目标的方向
        dx = self.target.x - self.brawler.x
        dy = self.target.y - self.brawler.y
        
        # 标准化方向向量
        length = max(1, math.sqrt(dx*dx + dy*dy))
        dx = dx / length
        dy = dy / length
        
        # 添加一些随机性
        if random.random() < 0.2:  # 20%的概率添加随机移动
            dx += random.uniform(-0.3, 0.3)
            dy += random.uniform(-0.3, 0.3)
            
            # 重新标准化
            length = max(1, math.sqrt(dx*dx + dy*dy))
            dx = dx / length
            dy = dy / length
        
        self.brawler.move(dx, dy)
    
    def _retreat_behavior(self):
        # 计算远离目标的方向
        dx = self.brawler.x - self.target.x
        dy = self.brawler.y - self.target.y
        
        # 标准化方向向量
        length = max(1, math.sqrt(dx*dx + dy*dy))
        dx = dx / length
        dy = dy / length
        
        # 添加一些随机性
        dx += random.uniform(-0.2, 0.2)
        dy += random.uniform(-0.2, 0.2)
        
        self.brawler.move(dx, dy)

# 创建玩家和AI角色（调整初始位置）
ai_brawler = Brawler(400, SCREEN_HEIGHT // 2, BLUE, health=120, attack_damage=12, speed=7)  # 蓝色AI角色（降低能力）
player_brawler = Brawler(1200, SCREEN_HEIGHT // 2, RED, health=100, attack_damage=20, speed=10)  # 红色玩家角色

# 创建AI控制器
ai_controller = AI(ai_brawler, player_brawler)

# 游戏状态
running = True
clock = pygame.time.Clock()
game_over = False
show_controls = True
start_time = pygame.time.get_ticks()

# 记录按键状态
space_pressed = False
s_pressed = False
shift_pressed = False
enter_pressed = False

# 模式选择界面变量
mode_selection = 0  # 0: PVE
animation_time = 0
menu_particles = []  # 菜单界面的粒子效果

# 文字渲染函数，带黑色边框以提高可见度
def draw_text_with_outline(surface, text, font, x, y, text_color, outline_color=BLACK, center=False):
    # 绘制黑色轮廓
    text_surface_outline = font.render(text, True, outline_color)
    if center:
        text_rect = text_surface_outline.get_rect(center=(x, y))
    else:
        text_rect = text_surface_outline.get_rect(topleft=(x, y))
    
    # 在每个方向上偏移1像素绘制轮廓
    for dx, dy in [(-1, -1), (-1, 1), (1, -1), (1, 1), (-2, 0), (2, 0), (0, -2), (0, 2)]:
        if center:
            surface.blit(text_surface_outline, (text_rect.x + dx, text_rect.y + dy))
        else:
            surface.blit(text_surface_outline, (x + dx, y + dy))
    
    # 绘制主要文字
    text_surface = font.render(text, True, text_color)
    if center:
        surface.blit(text_surface, text_rect)
    else:
        surface.blit(text_surface, (x, y))

# 创建菜单粒子效果
def create_menu_particles():
    global menu_particles
    menu_particles = []
    
    # 创建随机粒子
    for _ in range(60):
        x = random.randint(0, SCREEN_WIDTH)
        y = random.randint(0, SCREEN_HEIGHT)
        size = random.randint(2, 6)
        speed = random.uniform(0.3, 1.2)
        lifetime = random.randint(300, 600)
        
        if random.random() < 0.5:
            color = RED
        else:
            color = BLUE
            
        menu_particles.append({
            'x': x,
            'y': y,
            'size': size,
            'speed': speed,
            'angle': random.uniform(0, 2 * math.pi),
            'lifetime': lifetime,
            'color': color
        })

# 更新菜单粒子
def update_menu_particles():
    global menu_particles
    
    for particle in menu_particles[:]:
        # 更新位置
        particle['x'] += math.cos(particle['angle']) * particle['speed']
        particle['y'] += math.sin(particle['angle']) * particle['speed']
        
        # 边界检查
        if (particle['x'] < 0 or particle['x'] > SCREEN_WIDTH or 
            particle['y'] < 0 or particle['y'] > SCREEN_HEIGHT):
            particle['angle'] = random.uniform(0, 2 * math.pi)
        
        # 更新生命周期
        particle['lifetime'] -= 1
        
        if particle['lifetime'] <= 0:
            menu_particles.remove(particle)
            
            # 创建新粒子
            x = random.randint(0, SCREEN_WIDTH)
            y = random.randint(0, SCREEN_HEIGHT)
            size = random.randint(2, 6)
            speed = random.uniform(0.3, 1.2)
            lifetime = random.randint(300, 600)
            
            if random.random() < 0.5:
                color = RED
            else:
                color = BLUE
                
            menu_particles.append({
                'x': x,
                'y': y,
                'size': size,
                'speed': speed,
                'angle': random.uniform(0, 2 * math.pi),
                'lifetime': lifetime,
                'color': color
            })

# 绘制模式选择界面
def draw_mode_selection():
    global animation_time
    
    # 更新动画时间
    animation_time += 1
    
    # 更新粒子
    update_menu_particles()
    
    # 清屏
    screen.fill((20, 20, 30))  # 深蓝色背景
    
    # 绘制粒子
    for particle in menu_particles:
        pygame.draw.circle(screen, particle['color'], 
                        (int(particle['x']), int(particle['y'])), 
                        particle['size'])
    
    # 绘制标题
    title_y = 150 + math.sin(animation_time / 20) * 10  # 轻微的浮动效果
    draw_text_with_outline(screen, "荒野乱斗模拟器", title_font, SCREEN_WIDTH/2, title_y, YELLOW, center=True)
    
    # 绘制开始游戏按钮
    button_color = BRIGHT_RED
    
    # 开始游戏按钮
    pygame.draw.rect(screen, button_color, (SCREEN_WIDTH/2 - 250, 450, 500, 100), 4, border_radius=20)
    draw_text_with_outline(screen, "开始游戏", large_font, SCREEN_WIDTH/2, 500, button_color, center=True)
    
    # 绘制说明
    instruction_y = 650 + math.sin(animation_time / 15 + 2) * 5  # 不同的浮动频率
    draw_text_with_outline(screen, "按回车键开始游戏", game_font, SCREEN_WIDTH/2, instruction_y, WHITE, center=True)
    
    # 创作者信息
    draw_text_with_outline(screen, "V1.0", game_font, SCREEN_WIDTH - 100, SCREEN_HEIGHT - 50, (150, 150, 150), center=True)

# 初始化游戏
def init_game():
    global player_brawler, ai_brawler, ai_controller, game_over, show_controls, start_time
    global space_pressed, s_pressed, shift_pressed
    
    # 重置游戏状态
    game_over = False
    show_controls = True
    start_time = pygame.time.get_ticks()
    space_pressed = False
    s_pressed = False
    shift_pressed = False
    
    # PVE模式：玩家对抗AI
    player_brawler = Brawler(1200, SCREEN_HEIGHT // 2, RED, health=100, attack_damage=20, speed=10)
    ai_brawler = Brawler(400, SCREEN_HEIGHT // 2, BLUE, health=120, attack_damage=12, speed=7)
    ai_controller = AI(ai_brawler, player_brawler)

# 重新开始游戏函数
def restart_game():
    global ai_brawler, player_brawler, ai_controller, game_over, show_controls, start_time
    global space_pressed, s_pressed, shift_pressed
    
    # 重新初始化游戏
    init_game()

# 创建初始粒子
create_menu_particles()

while running:
    # 计算时间和帧率
    current_time = pygame.time.get_ticks()
    
    # 控制说明显示3秒
    if current_time - start_time > 3000 and current_game_mode != GAME_MODE_MENU:
        show_controls = False
    
    # 单一事件处理循环
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        if event.type == pygame.KEYDOWN:
            if current_game_mode == GAME_MODE_MENU:
                # 模式选择界面的按键处理
                if event.key == pygame.K_RETURN:
                    enter_pressed = True
                    current_game_mode = GAME_MODE_PVE
                    # 初始化游戏
                    init_game()
            else:
                # 游戏中的按键处理
                # PVE模式下的按键处理
                if event.key == pygame.K_SPACE and not game_over:
                    space_pressed = True
                    if player_brawler.attack(ai_brawler):
                        print("攻击命中!")
                
                # 处理超级技能
                elif event.key == pygame.K_s and not game_over:
                    s_pressed = True
                    print("按下S键，尝试使用超级技能")
                    if player_brawler.use_super(ai_brawler):
                        print("S键超级技能释放成功!")
                    else:
                        print(f"S键超级技能释放失败! 充能: {player_brawler.super_charge}/{player_brawler.super_max_charge}")
                
                # 通用处理
                # 处理R键和ESC键
                if event.key == pygame.K_r and game_over:
                    restart_game()
                elif event.key == pygame.K_ESCAPE:
                    if game_over:
                        running = False
                    else:
                        # 返回模式选择界面
                        current_game_mode = GAME_MODE_MENU
                
                # 添加A键切换攻击范围显示
                elif event.key == pygame.K_a and not game_over:
                    player_brawler.show_range = not player_brawler.show_range
                    ai_brawler.show_range = not ai_brawler.show_range
                
                # 处理SHIFT键
                elif event.key == pygame.K_LSHIFT:
                    shift_pressed = True
        
        if event.type == pygame.KEYUP:
            if event.key == pygame.K_SPACE:
                space_pressed = False
            elif event.key == pygame.K_s:
                s_pressed = False
            elif event.key == pygame.K_LSHIFT:
                shift_pressed = False
            elif event.key == pygame.K_RETURN:
                enter_pressed = False
    
    if current_game_mode == GAME_MODE_MENU:
        # 绘制模式选择界面
        draw_mode_selection()
    else:
        if not game_over:
            # 获取按键状态进行移动
            keys = pygame.key.get_pressed()
            
            # === PVE模式的更新逻辑 ===
            # 玩家移动（方向键）
            p_dx = 0
            p_dy = 0
            if keys[pygame.K_LEFT]:
                p_dx = -1
            if keys[pygame.K_RIGHT]:
                p_dx = 1
            if keys[pygame.K_UP]:
                p_dy = -1
            if keys[pygame.K_DOWN]:
                p_dy = 1
            player_brawler.move(p_dx, p_dy)
            
            # 使用持续按下状态进行攻击（可选）
            if keys[pygame.K_SPACE] and player_brawler.attack_cooldown <= 0:
                player_brawler.attack(ai_brawler)
            
            # SHIFT+S组合键触发超级技能
            if keys[pygame.K_s] and keys[pygame.K_LSHIFT] and player_brawler.super_charged:
                if player_brawler.use_super(ai_brawler):
                    print("SHIFT+S组合键触发超级技能成功!")
            
            # 更新玩家超级技能状态
            player_brawler.update_super()
            
            # 更新AI
            ai_controller.update()
            
            # 更新攻击冷却时间
            if player_brawler.attack_cooldown > 0:
                player_brawler.attack_cooldown -= 1
            if ai_brawler.attack_cooldown > 0:
                ai_brawler.attack_cooldown -= 1
            
            # 检查游戏是否结束
            if player_brawler.health <= 0 or ai_brawler.health <= 0:
                game_over = True
        
        # 绘制游戏
        screen.fill(BLACK)
        
        # PVE模式绘制
        player_brawler.draw(screen)
        ai_brawler.draw(screen)
        
        # 绘制控制说明背景
        pygame.draw.rect(screen, (40, 40, 40), (10, 10, 750, 50))
        pygame.draw.rect(screen, (40, 40, 40), (10, 70, 850, 50))
        
        # 显示控制说明（使用带轮廓的文字）
        draw_text_with_outline(screen, "电脑对手(蓝): AI控制", game_font, 20, 20, BRIGHT_BLUE)
        draw_text_with_outline(screen, "玩家(红): 方向键移动, 空格攻击, S键使用超级技能 (充满时可用)", game_font, 20, 80, BRIGHT_RED)
        
        # 显示超级技能说明
        if player_brawler.super_charged:
            pygame.draw.rect(screen, (40, 40, 40, 200), (10, 130, 650, 50))
            draw_text_with_outline(screen, "超级技能已充满! 按S键或SHIFT+S使用! (充能值: 100/100)", game_font, 20, 140, YELLOW)
            
            # 添加闪烁提示
            if current_time % 1000 < 500:  # 每秒闪烁
                pygame.draw.rect(screen, YELLOW, (570, 140, 20, 20), 3)
        else:
            # 显示充能进度
            pygame.draw.rect(screen, (40, 40, 40, 200), (10, 130, 550, 50))
            draw_text_with_outline(screen, f"超级技能充能中: {int(player_brawler.super_charge)}/100 (攻击敌人可加速充能)", game_font, 20, 140, PURPLE)
        
        # 显示额外信息
        if show_controls:
            # 绘制提示背景
            info_bg = pygame.Surface((1400, 80), pygame.SRCALPHA)
            info_bg.fill((0, 0, 0, 220))
            screen.blit(info_bg, (SCREEN_WIDTH/2 - 700, SCREEN_HEIGHT - 100))
            
            # 绘制带轮廓的提示文字
            draw_text_with_outline(
                screen, 
                "提示: 靠近电脑对手并按空格键攻击! 超级技能可治疗自己和伤害敌人", 
                large_font, 
                SCREEN_WIDTH/2, 
                SCREEN_HEIGHT - 60,
                YELLOW,
                center=True
            )
        
        # 如果游戏结束，显示结果
        if game_over:
            # 绘制半透明背景
            result_bg = pygame.Surface((SCREEN_WIDTH, 300), pygame.SRCALPHA)
            result_bg.fill((0, 0, 0, 230))
            screen.blit(result_bg, (0, SCREEN_HEIGHT/2 - 150))
            
            # 绘制游戏结束文字
            if player_brawler.health <= 0:
                draw_text_with_outline(
                    screen, 
                    "电脑获胜!", 
                    title_font, 
                    SCREEN_WIDTH/2, 
                    SCREEN_HEIGHT/2 - 40,
                    BRIGHT_BLUE,
                    center=True
                )
            else:
                draw_text_with_outline(
                    screen, 
                    "玩家获胜!", 
                    title_font, 
                    SCREEN_WIDTH/2, 
                    SCREEN_HEIGHT/2 - 40,
                    BRIGHT_RED,
                    center=True
                )
            
            # 显示重新开始提示
            draw_text_with_outline(
                screen, 
                "按R键重新开始 或 ESC键返回菜单", 
                large_font, 
                SCREEN_WIDTH/2, 
                SCREEN_HEIGHT/2 + 80,
                WHITE,
                center=True
            )
        
        # 在屏幕右上角添加返回菜单按钮
        if not game_over:
            pygame.draw.rect(screen, (60, 60, 60), (SCREEN_WIDTH - 200, 10, 180, 50), border_radius=10)
            draw_text_with_outline(screen, "ESC返回菜单", game_font, SCREEN_WIDTH - 110, 35, WHITE, center=True)
    
    pygame.display.flip()
    clock.tick(60)

# 退出Pygame
pygame.quit()
