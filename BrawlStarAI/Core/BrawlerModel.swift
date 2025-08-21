import Foundation
import SwiftUI

// 表示游戏中的角色类型
enum BrawlerType {
    case player
    case ai
}

// 角色状态
enum BrawlerState {
    case idle
    case moving
    case attacking
    case usingSuper
    case retreating
}

// 角色模型类
struct Brawler: Identifiable {
    let id: UUID = UUID()
    let type: BrawlerType
    
    // 位置相关
    var position: CGPoint
    var radius: CGFloat = 40
    var speed: CGFloat = 10
    var rotation: Double = 0
    
    // 生命值相关
    var health: CGFloat = 100
    var maxHealth: CGFloat = 100
    
    // 攻击相关
    var attackDamage: CGFloat = 20
    var attackRange: CGFloat = 160
    var attackCooldown: Int = 0
    var attackCooldownTime: Int = 30
    var showRange: Bool = true
    
    // 超级技能相关
    var superCharged: Bool = false
    var superCharge: CGFloat = 0
    var superMaxCharge: CGFloat = 100
    var superChargeRate: CGFloat = 2.0
    var superHealAmount: CGFloat = 50
    var superDamage: CGFloat = 30
    var superRange: CGFloat = 250
    var superCooldown: Int = 0
    var superCooldownTime: Int = 60
    var superEffectTime: Int = 0
    var superActive: Bool = false
    var wasLastFrameSuperCharged: Bool = false // 添加跟踪上一帧超级技能状态的属性
    
    // 状态相关
    var state: BrawlerState = .idle
    
    // 初始化方法
    init(type: BrawlerType, position: CGPoint) {
        self.type = type
        self.position = position
        
        // 根据类型设置不同的属性
        switch type {
        case .player:
            self.health = 100
            self.maxHealth = 100
            self.attackDamage = 20
            self.speed = 10
            // 玩家开始时超级技能已充满
            self.superCharge = self.superMaxCharge
            self.superCharged = true
        case .ai:
            self.health = 120
            self.maxHealth = 120
            self.attackDamage = 12
            self.speed = 7
            // AI开始时超级技能已充满
            self.superCharge = self.superMaxCharge
            self.superCharged = true
        }
    }
    
    // 计算属性
    var color: Color {
        switch type {
        case .player:
            return .red
        case .ai:
            return .blue
        }
    }
    
    var brightColor: Color {
        switch type {
        case .player:
            return Color(red: 1.0, green: 0.2, blue: 0.2)
        case .ai:
            return Color(red: 0.2, green: 0.2, blue: 1.0)
        }
    }
    
    var superColor: Color {
        switch type {
        case .player:
            return .orange
        case .ai:
            return .cyan
        }
    }
    
    // 移动角色
    mutating func move(dx: CGFloat, dy: CGFloat, screenSize: CGSize) {
        let newX = position.x + dx * speed
        let newY = position.y + dy * speed
        
        // 边界检查
        position.x = min(max(radius, newX), screenSize.width - radius)
        position.y = min(max(radius, newY), screenSize.height - radius)
    }
    
    // 计算到目标的距离
    func distanceTo(target: Brawler) -> CGFloat {
        return sqrt(pow(position.x - target.position.x, 2) + pow(position.y - target.position.y, 2))
    }
    
    // 攻击目标
    mutating func attack(target: inout Brawler) -> Bool {
        if attackCooldown <= 0 {
            let distance = distanceTo(target: target)
            if distance <= attackRange {
                // 目标受伤
                target.health -= attackDamage
                if target.health < 0 {
                    target.health = 0
                }
                
                // 设置冷却
                attackCooldown = attackCooldownTime
                
                // 攻击命中增加超级技能充能
                superCharge += 25
                if superCharge >= superMaxCharge {
                    superCharge = superMaxCharge
                    superCharged = true
                }
                
                return true
            }
        }
        return false
    }
    
    // 使用超级技能
    mutating func useSuper(target: inout Brawler) -> Bool {
        if superCharged {
            // 治疗自己
            health += superHealAmount
            if health > maxHealth {
                health = maxHealth
            }
            
            // 伤害敌人
            let distance = distanceTo(target: target)
            if distance <= superRange {
                target.health -= superDamage
                if target.health < 0 {
                    target.health = 0
                }
            }
            
            // 重置超级技能状态
            superCharged = false
            superCharge = 0
            superCooldown = superCooldownTime
            superActive = true
            superEffectTime = 60
            
            return true
        }
        return false
    }
    
    // 更新状态
    mutating func update() {
        // 更新攻击冷却
        if attackCooldown > 0 {
            attackCooldown -= 1
        }
        
        // 自动充能超级技能
        if !superCharged && superCharge < superMaxCharge {
            superCharge += superChargeRate
            if superCharge >= superMaxCharge {
                superCharge = superMaxCharge
                superCharged = true
            }
        }
        
        // 更新超级技能冷却
        if superCooldown > 0 {
            superCooldown -= 1
        }
        
        // 更新超级效果时间
        if superActive {
            superEffectTime -= 1
            if superEffectTime <= 0 {
                superActive = false
            }
        }
    }
} 