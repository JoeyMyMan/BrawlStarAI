import Foundation
import SwiftUI

// 粒子类型
enum ParticleType {
    case normal
    case wave
}

// 粒子结构体
struct Particle: Identifiable {
    let id = UUID()
    var position: CGPoint
    var velocity: CGVector
    var size: CGFloat
    var color: Color
    var lifetime: Int
    var type: ParticleType = .normal
    
    // 更新粒子状态
    mutating func update() {
        // 更新位置
        position.x += velocity.dx
        position.y += velocity.dy
        
        // 更新生命周期
        lifetime -= 1
        
        // 可选：根据生命周期缩小粒子
        if type == .normal {
            size = max(1, size - 0.5)
        }
    }
}

// 菜单粒子系统
class MenuParticleSystem: ObservableObject {
    @Published var particles: [Particle] = []
    private let screenSize: CGSize
    
    init(screenSize: CGSize) {
        self.screenSize = screenSize
        createParticles()
    }
    
    // 创建初始粒子
    func createParticles() {
        particles = []
        
        // 创建60个随机粒子
        for _ in 0..<60 {
            let x = CGFloat.random(in: 0..<screenSize.width)
            let y = CGFloat.random(in: 0..<screenSize.height)
            let size = CGFloat.random(in: 2...6)
            let speed = CGFloat.random(in: 0.3...1.2)
            let angle = Double.random(in: 0...(2 * .pi))
            let lifetime = Int.random(in: 300...600)
            
            // 随机颜色（红色或蓝色）
            let color: Color = Bool.random() ? .red : .blue
            
            let particle = Particle(
                position: CGPoint(x: x, y: y),
                velocity: CGVector(dx: cos(angle) * speed, dy: sin(angle) * speed),
                size: size,
                color: color,
                lifetime: lifetime
            )
            
            particles.append(particle)
        }
    }
    
    // 更新所有粒子
    func update() {
        for i in (0..<particles.count).reversed() {
            // 更新位置
            particles[i].update()
            
            // 边界检查
            if particles[i].position.x < 0 || particles[i].position.x > screenSize.width ||
               particles[i].position.y < 0 || particles[i].position.y > screenSize.height {
                // 改变方向
                let newAngle = Double.random(in: 0...(2 * .pi))
                particles[i].velocity = CGVector(
                    dx: cos(newAngle) * particles[i].velocity.dx.magnitude,
                    dy: sin(newAngle) * particles[i].velocity.dy.magnitude
                )
            }
            
            // 生命周期检查
            if particles[i].lifetime <= 0 {
                // 创建新粒子替换旧粒子
                let x = CGFloat.random(in: 0..<screenSize.width)
                let y = CGFloat.random(in: 0..<screenSize.height)
                let size = CGFloat.random(in: 2...6)
                let speed = CGFloat.random(in: 0.3...1.2)
                let angle = Double.random(in: 0...(2 * .pi))
                let lifetime = Int.random(in: 300...600)
                
                // 随机颜色
                let color: Color = Bool.random() ? .red : .blue
                
                particles[i] = Particle(
                    position: CGPoint(x: x, y: y),
                    velocity: CGVector(dx: cos(angle) * speed, dy: sin(angle) * speed),
                    size: size,
                    color: color,
                    lifetime: lifetime
                )
            }
        }
    }
}

// CGVector扩展，添加计算向量大小的属性
extension CGVector {
    var magnitude: CGFloat {
        return sqrt(dx * dx + dy * dy)
    }
} 