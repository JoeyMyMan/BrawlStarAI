import Foundation
import SwiftUI

// 子弹模型
struct Bullet: Identifiable {
    let id = UUID()
    
    // 位置和移动
    var position: CGPoint
    var direction: CGPoint // 归一化的方向向量
    let speed: CGFloat = 12.0 // 恒定速度
    
    // 外观
    var size: CGFloat = 10.0
    var color: Color
    
    // 状态
    var isActive: Bool = true
    var damage: CGFloat = 15.0
    var lifetime: Int = 60 // 子弹的生命周期，防止永远飞行
    var ownerType: BrawlerType // 记录子弹的发射者类型
    
    // 更新子弹位置
    mutating func update() {
        // 移动子弹
        position.x += direction.x * speed
        position.y += direction.y * speed
        
        // 减少生命周期
        lifetime -= 1
        if lifetime <= 0 {
            isActive = false
        }
    }
    
    // 检查是否击中目标
    func hitTest(target: Brawler) -> Bool {
        // 只检查敌对目标
        if ownerType == target.type {
            return false
        }
        
        // 计算到目标的距离
        let distance = sqrt(
            pow(position.x - target.position.x, 2) + 
            pow(position.y - target.position.y, 2)
        )
        
        // 如果距离小于目标半径，则命中
        return distance <= target.radius
    }
    
    // 检查是否超出屏幕边界
    func isOutOfBounds(screenSize: CGSize) -> Bool {
        return position.x < 0 || 
               position.x > screenSize.width || 
               position.y < 0 || 
               position.y > screenSize.height
    }
} 