import SwiftUI

// 游戏通知类型 / Game notification types
enum NotificationType {
    case info
    case success
    case warning
    case error
}

// 游戏通知视图 / Game notification view
struct NotificationView: View {
    let message: String
    let type: NotificationType
    let duration: Double
    
    @State private var isVisible = false
    @Binding var isPresented: Bool
    
    var body: some View {
        HStack {
            // 图标 / Icon
            Image(systemName: iconName)
                .foregroundColor(iconColor)
                .font(.headline)
                .padding(.trailing, 4)
            
            // 消息文本 / Message text
            Text(message)
                .font(.subheadline)
                .foregroundColor(.white)
                .lineLimit(2)
                .fixedSize(horizontal: false, vertical: true)
            
            Spacer()
        }
        .padding(.horizontal, 16)
        .padding(.vertical, 12)
        .background(backgroundColor)
        .cornerRadius(10)
        .shadow(color: .black.opacity(0.4), radius: 5, x: 0, y: 3)
        .opacity(isVisible ? 1 : 0)
        .offset(y: isVisible ? 0 : -20)
        .onAppear {
            withAnimation(.easeOut(duration: 0.3)) {
                isVisible = true
            }
            
            // 设置定时器，在指定时间后隐藏通知 / Set timer to hide notification after specified duration
            DispatchQueue.main.asyncAfter(deadline: .now() + duration) {
                withAnimation(.easeIn(duration: 0.3)) {
                    isVisible = false
                }
                
                // 完全消失后更新绑定值 / Update binding after completely disappearing
                DispatchQueue.main.asyncAfter(deadline: .now() + 0.3) {
                    isPresented = false
                }
            }
        }
    }
    
    // 获取图标名称 / Get icon name
    private var iconName: String {
        switch type {
        case .info:
            return "info.circle.fill"
        case .success:
            return "checkmark.circle.fill"
        case .warning:
            return "exclamationmark.triangle.fill"
        case .error:
            return "xmark.circle.fill"
        }
    }
    
    // 获取图标颜色 / Get icon color
    private var iconColor: Color {
        switch type {
        case .info:
            return .blue
        case .success:
            return .green
        case .warning:
            return .yellow
        case .error:
            return .red
        }
    }
    
    // 获取背景颜色 / Get background color
    private var backgroundColor: Color {
        switch type {
        case .info:
            return Color.blue.opacity(0.2)
        case .success:
            return Color.green.opacity(0.2)
        case .warning:
            return Color.yellow.opacity(0.2)
        case .error:
            return Color.red.opacity(0.2)
        }
    }
}

// 用于在游戏中显示通知的修饰器 / Modifier for displaying notifications in game
struct NotificationModifier: ViewModifier {
    @Binding var notificationData: (String, NotificationType, Double)?
    
    func body(content: Content) -> some View {
        ZStack {
            content
            
            // 通知容器 / Notification container
            VStack {
                if let data = notificationData {
                    NotificationView(
                        message: data.0,
                        type: data.1,
                        duration: data.2,
                        isPresented: .init(
                            get: { notificationData != nil },
                            set: { if !$0 { notificationData = nil } }
                        )
                    )
                    .padding(.top, 60)
                    .padding(.horizontal, 20)
                    .transition(.move(edge: .top))
                }
                
                Spacer()
            }
        }
    }
}

// 便捷扩展 / Convenience extension
extension View {
    func withNotification(notificationData: Binding<(String, NotificationType, Double)?>) -> some View {
        self.modifier(NotificationModifier(notificationData: notificationData))
    }
}

#Preview {
    VStack {
        Spacer()
        
        NotificationView(
            message: "超级技能已充满! / Super ability ready!",
            type: .success,
            duration: 2.0,
            isPresented: .constant(true)
        )
        
        Spacer().frame(height: 20)
        
        NotificationView(
            message: "超级技能充能中... / Super ability charging...",
            type: .info,
            duration: 2.0,
            isPresented: .constant(true)
        )
        
        Spacer().frame(height: 20)
        
        NotificationView(
            message: "警告: 生命值低 / Warning: Low health",
            type: .warning,
            duration: 2.0,
            isPresented: .constant(true)
        )
        
        Spacer().frame(height: 20)
        
        NotificationView(
            message: "游戏结束：玩家获胜! / Game Over: Player Wins!",
            type: .error,
            duration: 2.0,
            isPresented: .constant(true)
        )
        
        Spacer()
    }
    .background(Color.black)
} 