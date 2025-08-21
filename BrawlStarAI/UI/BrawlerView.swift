import SwiftUI

// 角色视图组件
struct BrawlerView: View {
    let brawler: Brawler
    let showRange: Bool
    
    // 用于显示动画效果的状态
    @State private var isGlowing = false
    @State private var rotationDegrees: Double = 0
    
    var body: some View {
        ZStack {
            // 攻击范围（如果显示）
            if showRange && brawler.showRange {
                // 常规攻击范围
                Circle()
                    .stroke(brawler.color.opacity(0.5), lineWidth: 2)
                    .background(brawler.color.opacity(0.1))
                    .frame(width: brawler.attackRange * 2, height: brawler.attackRange * 2)
                    .opacity(sin(Date().timeIntervalSince1970 * 2) * 0.2 + 0.8)
                
                // 超级技能范围（如果已充能）
                if brawler.superCharged {
                    Circle()
                        .stroke(brawler.superColor.opacity(0.8), lineWidth: 2)
                        .background(brawler.superColor.opacity(0.1))
                        .frame(width: brawler.superRange * 2, height: brawler.superRange * 2)
                }
            }
            
            // 超级技能激活光环
            if brawler.superActive {
                Circle()
                    .stroke(Color.yellow, lineWidth: 3)
                    .frame(width: brawler.radius * 2.5 + sin(Date().timeIntervalSince1970 * 5) * 5,
                           height: brawler.radius * 2.5 + sin(Date().timeIntervalSince1970 * 5) * 5)
                    .opacity(0.6)
                    .shadow(color: .yellow, radius: 10, x: 0, y: 0)
                
                // 额外的外部光环
                Circle()
                    .stroke(brawler.superColor.opacity(0.5), lineWidth: 2)
                    .frame(width: brawler.radius * 3,
                           height: brawler.radius * 3)
            }
            
            // 攻击动画
            if brawler.state == .attacking {
                Circle()
                    .fill(brawler.brightColor)
                    .frame(width: brawler.radius * 2.2, height: brawler.radius * 2.2)
                    .opacity(isGlowing ? 0.0 : 0.5)
            }
            
            // 角色图像
            ZStack {
                // 角色外圈
                Circle()
                    .stroke(brawler.type == .player ? Color.white : Color.gray, lineWidth: 2)
                    .frame(width: brawler.radius * 2 + 4, height: brawler.radius * 2 + 4)
                
                // 角色图像
                if brawler.type == .player {
                    Image("Player")
                        .resizable()
                        .scaledToFit()
                        .frame(width: brawler.radius * 2, height: brawler.radius * 2)
                        .clipShape(Circle())
                } else {
                    Image("AI")
                        .resizable()
                        .scaledToFit()
                        .frame(width: brawler.radius * 2, height: brawler.radius * 2)
                        .clipShape(Circle())
                }
            }
            .rotationEffect(.degrees(rotationDegrees))
            
            // 角色状态指示器
            if brawler.state == .moving {
                // 移动状态的微小动画
            } else if brawler.state == .retreating {
                // 后退状态的视觉提示
                Image(systemName: "arrow.left.arrow.right")
                    .font(.system(size: 16))
                    .foregroundColor(.white)
                    .offset(y: -brawler.radius - 10)
            }
            
            // 生命值条
            VStack {
                // 向下偏移以放置在角色上方
                Spacer().frame(height: brawler.radius + 10)
                
                // 生命值条
                ZStack(alignment: .leading) {
                    // 背景
                    Rectangle()
                        .fill(Color.red)
                        .frame(width: 60, height: 8)
                        .cornerRadius(2)
                    
                    // 当前生命值
                    Rectangle()
                        .fill(Color.green)
                        .frame(width: 60 * (brawler.health / brawler.maxHealth), height: 8)
                        .cornerRadius(2)
                }
                
                // 超级技能充能条
                ZStack(alignment: .leading) {
                    // 背景
                    Rectangle()
                        .fill(Color.gray.opacity(0.5))
                        .frame(width: 60, height: 4)
                        .cornerRadius(2)
                    
                    // 当前充能
                    let superChargeWidth = 60 * (brawler.superCharge / brawler.superMaxCharge)
                    Rectangle()
                        .fill(brawler.superCharged ? Color.yellow : Color.purple)
                        .frame(width: superChargeWidth, height: 4)
                        .cornerRadius(2)
                }
            }
        }
        .onAppear {
            // 设置初始动画状态
            startAnimations()
        }
        .onChange(of: brawler.state) { _ in
            // 根据状态变化触发相应动画
            if brawler.state == .attacking {
                triggerAttackAnimation()
            } else if brawler.state == .usingSuper {
                triggerSuperAnimation()
            }
        }
    }
    
    // 启动基本动画
    private func startAnimations() {
        withAnimation(Animation.easeInOut(duration: 1.0).repeatForever()) {
            isGlowing = true
        }
    }
    
    // 攻击动画
    private func triggerAttackAnimation() {
        // 短暂的旋转动画
        withAnimation(Animation.easeInOut(duration: 0.3)) {
            rotationDegrees += 30
        }
        
        // 旋转后恢复
        DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
            withAnimation(Animation.easeInOut(duration: 0.2)) {
                rotationDegrees = 0
            }
        }
    }
    
    // 超级技能动画
    private func triggerSuperAnimation() {
        // 更明显的旋转动画
        withAnimation(Animation.easeInOut(duration: 0.5)) {
            rotationDegrees += 360
        }
    }
}

#Preview {
    ZStack {
        Color.black.edgesIgnoringSafeArea(.all)
        BrawlerView(
            brawler: Brawler(
                type: .player, 
                position: CGPoint(x: 200, y: 200)
            ),
            showRange: true
        )
    }
} 