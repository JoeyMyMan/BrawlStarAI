//
//  ContentView.swift
//  BrawlStarAI
//
//  Created by 小麦克 on 2025/7/16.
//

import SwiftUI

struct ContentView: View {
    var body: some View {
        GameView()
            .edgesIgnoringSafeArea(.all)
            .statusBarHidden(true)
            // 确保所有触摸事件都正确传递，防止SwiftUI手势被截断
            .gesture(DragGesture(minimumDistance: 0).onChanged { _ in })
    }
}

#Preview {
    ContentView()
}
