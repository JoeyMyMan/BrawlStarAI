import SwiftUI

// 遥感控制视图
struct JoystickView: View {
    // 遥感位置和状态
    @Binding var dragLocation: CGPoint
    @Binding var isDragging: Bool
    
    // 遥感大小和限制
    let outerDiameter: CGFloat
    let innerDiameter: CGFloat
    let maxDistance: CGFloat
    
    // 移动回调函数
    let onMove: (CGFloat, CGFloat) -> Void
    
    // 中心点
    let centerPoint: CGPoint
    
    init(
        dragLocation: Binding<CGPoint>,
        isDragging: Binding<Bool>,
        outerDiameter: CGFloat = 150,
        innerDiameter: CGFloat = 60,
        maxDistance: CGFloat? = nil,
        centerPoint: CGPoint,
        onMove: @escaping (CGFloat, CGFloat) -> Void
    ) {
        self._dragLocation = dragLocation
        self._isDragging = isDragging
        self.outerDiameter = outerDiameter
        self.innerDiameter = innerDiameter
        self.maxDistance = maxDistance ?? (outerDiameter - innerDiameter) / 2
        self.centerPoint = centerPoint
        self.onMove = onMove
    }
    
    var body: some View {
        ZStack {
            // 调试背景 - 显示整个可交互区域
            Rectangle()
                .fill(Color.blue.opacity(0.1))
                .frame(width: outerDiameter + 20, height: outerDiameter + 20)
                .position(centerPoint)
            
            // 外圈
            Circle()
                .stroke(Color.white.opacity(0.6), lineWidth: 4)
                .fill(Color.white.opacity(0.1))
                .frame(width: outerDiameter, height: outerDiameter)
                .position(centerPoint)
            
            // 内圈（可拖动部分）
            Circle()
                .fill(Color.white.opacity(0.8))
                .overlay(
                    Circle()
                        .stroke(Color.white, lineWidth: 2)
                        .shadow(color: .white, radius: 5)
                )
                .frame(width: innerDiameter, height: innerDiameter)
                .position(isDragging ? dragLocation : centerPoint)
        }
        .contentShape(Rectangle())
        .gesture(
            DragGesture(minimumDistance: 0)
                .onChanged { gesture in
                    // 记录拖动状态
                    isDragging = true
                    
                    // 计算相对于中心的位置
                    let deltaX = gesture.location.x - centerPoint.x
                    let deltaY = gesture.location.y - centerPoint.y
                    
                    // 计算拖动距离
                    let distance = sqrt(deltaX * deltaX + deltaY * deltaY)
                    
                    // 限制拖动范围
                    if distance <= maxDistance {
                        dragLocation = gesture.location
                    } else {
                        // 等比缩放位置到最大距离
                        let scale = maxDistance / distance
                        let newDeltaX = deltaX * scale
                        let newDeltaY = deltaY * scale
                        dragLocation = CGPoint(
                            x: centerPoint.x + newDeltaX,
                            y: centerPoint.y + newDeltaY
                        )
                    }
                    
                    // 计算归一化方向向量（-1到1范围）
                    let normalizedDeltaX = min(max(deltaX / maxDistance, -1), 1)
                    let normalizedDeltaY = min(max(deltaY / maxDistance, -1), 1)
                    
                    // 将位置变化传递给回调
                    onMove(normalizedDeltaX, normalizedDeltaY)
                }
                .onEnded { _ in
                    // 重置状态
                    isDragging = false
                    dragLocation = centerPoint
                    
                    // 通知移动结束
                    onMove(0, 0)
                }
        )
    }
}

// 简化的遥感视图，用于在界面底部显示
struct FixedJoystickView: View {
    // 移动回调函数
    let onMove: (CGFloat, CGFloat) -> Void
    
    // 遥感状态
    @State private var dragLocation: CGPoint = .zero
    @State private var isDragging: Bool = false
    @State private var centerPoint: CGPoint = .zero
    
    // 配置
    let size: CGFloat
    
    var body: some View {
        GeometryReader { geometry in
            ZStack {
                // 摇杆视图
                JoystickView(
                    dragLocation: $dragLocation,
                    isDragging: $isDragging,
                    outerDiameter: size * 0.8,
                    innerDiameter: size * 0.4,
                    centerPoint: centerPoint,
                    onMove: onMove
                )
            }
            .frame(width: size, height: size)
            .onAppear {
                centerPoint = CGPoint(x: size / 2, y: size / 2)
                dragLocation = centerPoint
            }
        }
    }
}

// 预览
#Preview {
    ZStack {
        Color.black.edgesIgnoringSafeArea(.all)
        
        JoystickView(
            dragLocation: .constant(CGPoint(x: 150, y: 150)),
            isDragging: .constant(false),
            centerPoint: CGPoint(x: 150, y: 150),
            onMove: { _, _ in }
        )
    }
} 