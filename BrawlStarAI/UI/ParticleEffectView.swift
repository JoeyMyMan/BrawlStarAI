import SwiftUI

// 粒子效果视图
struct ParticleEffectView: View {
    let particles: [Particle]
    
    var body: some View {
        ZStack {
            // 绘制所有粒子
            ForEach(particles) { particle in
                if particle.type == .normal {
                    // 普通粒子使用圆形
                    Circle()
                        .fill(particle.color)
                        .frame(width: particle.size, height: particle.size)
                        .position(particle.position)
                } else if particle.type == .wave {
                    // 波浪粒子使用环形
                    Circle()
                        .stroke(particle.color, lineWidth: 2)
                        .frame(width: particle.size * 2, height: particle.size * 2)
                        .position(particle.position)
                }
            }
        }
    }
}

// 组合所有粒子效果的视图
struct AllParticleEffectsView: View {
    let attackParticles: [Particle]
    let hitEffects: [Particle]
    let superParticles: [Particle]
    
    var body: some View {
        ZStack {
            // 攻击粒子
            ParticleEffectView(particles: attackParticles)
            
            // 命中效果
            ParticleEffectView(particles: hitEffects)
            
            // 超级技能粒子
            ParticleEffectView(particles: superParticles)
        }
    }
}

#Preview {
    ZStack {
        Color.black.edgesIgnoringSafeArea(.all)
        
        // 预览的示例粒子
        ParticleEffectView(particles: [
            Particle(
                position: CGPoint(x: 200, y: 200),
                velocity: CGVector(dx: 2, dy: 1),
                size: 10,
                color: .red,
                lifetime: 20
            ),
            Particle(
                position: CGPoint(x: 220, y: 220),
                velocity: CGVector(dx: -1, dy: 2),
                size: 8,
                color: .blue,
                lifetime: 15
            ),
            Particle(
                position: CGPoint(x: 180, y: 180),
                velocity: CGVector(dx: 1, dy: -2),
                size: 12,
                color: .orange,
                lifetime: 25,
                type: .wave
            )
        ])
    }
} 