package com.genius.appguard

import android.app.Application
import android.content.Context
import com.genius.appguard.di.AppContainer

class AppGuardApplication : Application() {
    lateinit var container: AppContainer
        private set

    override fun onCreate() {
        super.onCreate()
        container = AppContainer(this)
    }
}

val Context.appContainer: AppContainer
    get() = (applicationContext as AppGuardApplication).container
