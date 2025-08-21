import SwiftUI
import Combine

// 测试工具类
class GameTester {
    // 游戏引擎实例
    private let gameEngine: GameEngine
    
    // 测试状态
    private var cancellables = Set<AnyCancellable>()
    private var lastPlayerPosition: CGPoint = .zero
    private var originalPlayerPosition: CGPoint = .zero
    private var testResults: [String: Bool] = [:]
    private var isTestRunning = false
    
    // 初始化测试器
    init(gameEngine: GameEngine) {
        self.gameEngine = gameEngine
        // 保存初始玩家位置
        self.originalPlayerPosition = gameEngine.player.position
    }
    
    // 运行完整测试套件
    func runFullTestSuite() -> [String: Bool] {
        isTestRunning = true
        testResults = [:]
        
        // 测试移动功能
        testMovement()
        
        // 测试攻击功能
        testAttack()
        
        // 测试超级技能
        testSuperSkill()
        
        isTestRunning = false
        return testResults
    }
    
    // 测试角色移动功能
    private func testMovement() {
        // 保存起始位置
        originalPlayerPosition = gameEngine.player.position
        lastPlayerPosition = originalPlayerPosition
        
        // 测试向上移动
        gameEngine.movePlayer(dx: 0, dy: -1)
        if gameEngine.player.position.y < lastPlayerPosition.y {
            testResults["向上移动"] = true
        } else {
            testResults["向上移动"] = false
        }
        lastPlayerPosition = gameEngine.player.position
        
        // 测试向下移动
        gameEngine.movePlayer(dx: 0, dy: 1)
        if gameEngine.player.position.y > lastPlayerPosition.y {
            testResults["向下移动"] = true
        } else {
            testResults["向下移动"] = false
        }
        lastPlayerPosition = gameEngine.player.position
        
        // 测试向左移动
        gameEngine.movePlayer(dx: -1, dy: 0)
        if gameEngine.player.position.x < lastPlayerPosition.x {
            testResults["向左移动"] = true
        } else {
            testResults["向左移动"] = false
        }
        lastPlayerPosition = gameEngine.player.position
        
        // 测试向右移动
        gameEngine.movePlayer(dx: 1, dy: 0)
        if gameEngine.player.position.x > lastPlayerPosition.x {
            testResults["向右移动"] = true
        } else {
            testResults["向右移动"] = false
        }
        
        // 重置位置
        resetPlayerPosition()
    }
    
    // 测试攻击功能
    private func testAttack() {
        // 保存初始AI生命值
        let originalAIHealth = gameEngine.ai.health
        
        // 将玩家移动到AI旁边
        let dx = gameEngine.ai.position.x - gameEngine.player.position.x
        let dy = gameEngine.ai.position.y - gameEngine.player.position.y
        let distance = sqrt(dx*dx + dy*dy)
        
        // 计算移动方向
        let moveX = dx / distance
        let moveY = dy / distance
        
        // 移动到攻击范围内
        gameEngine.player.position = CGPoint(
            x: gameEngine.ai.position.x - moveX * gameEngine.player.attackRange * 0.9,
            y: gameEngine.ai.position.y - moveY * gameEngine.player.attackRange * 0.9
        )
        
        // 执行攻击
        gameEngine.playerAttack()
        
        // 验证是否造成伤害
        if gameEngine.ai.health < originalAIHealth {
            testResults["攻击功能"] = true
        } else {
            testResults["攻击功能"] = false
        }
        
        // 重置位置
        resetPlayerPosition()
    }
    
    // 测试超级技能功能
    private func testSuperSkill() {
        // 保存初始生命值
        let originalPlayerHealth = gameEngine.player.health
        let originalAIHealth = gameEngine.ai.health
        
        // 确保超级技能已充满
        gameEngine.player.superCharged = true
        gameEngine.player.superCharge = gameEngine.player.superMaxCharge
        
        // 将玩家移动到AI旁边
        let dx = gameEngine.ai.position.x - gameEngine.player.position.x
        let dy = gameEngine.ai.position.y - gameEngine.player.position.y
        let distance = sqrt(dx*dx + dy*dy)
        
        // 计算移动方向
        let moveX = dx / distance
        let moveY = dy / distance
        
        // 移动到超级技能范围内
        gameEngine.player.position = CGPoint(
            x: gameEngine.ai.position.x - moveX * gameEngine.player.superRange * 0.9,
            y: gameEngine.ai.position.y - moveY * gameEngine.player.superRange * 0.9
        )
        
        // 使用超级技能
        gameEngine.playerUseSuper()
        
        // 验证是否生效
        if gameEngine.player.health > originalPlayerHealth && 
           gameEngine.ai.health < originalAIHealth && 
           !gameEngine.player.superCharged {
            testResults["超级技能"] = true
        } else {
            testResults["超级技能"] = false
        }
        
        // 重置位置
        resetPlayerPosition()
    }
    
    // 重置玩家位置
    private func resetPlayerPosition() {
        gameEngine.player.position = originalPlayerPosition
    }
}

// 添加测试按钮视图
struct TestButton: View {
    let gameEngine: GameEngine
    @Binding var testResults: [String: Bool]
    @Binding var isTestRunning: Bool
    
    var body: some View {
        Button(action: {
            isTestRunning = true
            
            // 运行测试
            DispatchQueue.global().async {
                let tester = GameTester(gameEngine: gameEngine)
                let results = tester.runFullTestSuite()
                
                // 主线程更新UI
                DispatchQueue.main.async {
                    testResults = results
                    isTestRunning = false
                }
            }
        }) {
            HStack {
                Image(systemName: "checkmark.circle")
                Text("测试")
            }
            .foregroundColor(.white)
            .padding(10)
            .background(Color.purple.opacity(0.8))
            .cornerRadius(10)
        }
    }
}

// 测试结果视图
struct TestResultsView: View {
    let results: [String: Bool]
    let onClose: () -> Void
    
    var body: some View {
        VStack(spacing: 10) {
            Text("测试结果")
                .font(.headline)
                .padding()
            
            ForEach(Array(results.keys.sorted()), id: \.self) { key in
                HStack {
                    Text(key)
                    Spacer()
                    Image(systemName: results[key] == true ? "checkmark.circle.fill" : "xmark.circle.fill")
                        .foregroundColor(results[key] == true ? .green : .red)
                }
                .padding(.horizontal)
            }
            
            Button("关闭") {
                onClose()
            }
            .padding()
            .background(Color.blue)
            .foregroundColor(.white)
            .cornerRadius(8)
            .padding(.top)
        }
        .padding()
        .frame(width: 300, height: 300)
        .background(Color.black.opacity(0.9))
        .cornerRadius(15)
        .shadow(radius: 10)
    }
} 