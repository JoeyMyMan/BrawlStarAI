import SwiftUI

struct BulletView: View {
    let bullet: Bullet
    
    var body: some View {
        Circle()
            .fill(bullet.color)
            .frame(width: bullet.size, height: bullet.size)
            .shadow(color: bullet.color.opacity(0.8), radius: 2)
            // 添加拖尾效果
            .overlay(
                Circle()
                    .fill(bullet.color.opacity(0.4))
                    .frame(width: bullet.size * 1.5, height: bullet.size * 1.5)
                    .blur(radius: 2)
            )
    }
}

// 用于显示所有子弹的视图
struct BulletsView: View {
    let bullets: [Bullet]
    
    var body: some View {
        ZStack {
            ForEach(bullets) { bullet in
                BulletView(bullet: bullet)
                    .position(bullet.position)
            }
        }
    }
}

#Preview {
    // 预览示例
    let exampleBullets = [
        Bullet(
            position: CGPoint(x: 100, y: 100),
            direction: CGPoint(x: 1, y: 0),
            color: .red,
            ownerType: .player
        ),
        Bullet(
            position: CGPoint(x: 150, y: 150),
            direction: CGPoint(x: 0, y: 1),
            color: .blue,
            ownerType: .ai
        )
    ]
    
    return BulletsView(bullets: exampleBullets)
        .background(Color.black)
        .frame(width: 300, height: 300)
} 