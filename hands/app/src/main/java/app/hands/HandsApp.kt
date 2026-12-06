package app.hands

import android.app.Application
import app.hands.core.AppGraph

class HandsApp : Application() {
    lateinit var graph: AppGraph
        private set

    override fun onCreate() {
        super.onCreate()
        graph = AppGraph(this)
    }
}

val android.content.Context.graph: AppGraph get() = (applicationContext as HandsApp).graph
