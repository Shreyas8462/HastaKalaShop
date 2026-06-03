package com.hastakala.shop.data
import android.content.Context
import androidx.room.*
import androidx.sqlite.db.SupportSQLiteDatabase
import kotlinx.coroutines.*

@Database(entities = [Item::class, Variant::class, SaleRecord::class], version = 1)
abstract class AppDatabase : RoomDatabase() {
    abstract fun shopDao(): ShopDao
    companion object {
        @Volatile private var INSTANCE: AppDatabase? = null
        fun getDatabase(context: Context, scope: CoroutineScope): AppDatabase {
            return INSTANCE ?: synchronized(this) {
                val instance = Room.databaseBuilder(context.applicationContext, AppDatabase::class.java, "hastakala_db")
                    .addCallback(object : RoomDatabase.Callback() {
                        override fun onCreate(db: SupportSQLiteDatabase) {
                            super.onCreate(db)
                            scope.launch(Dispatchers.IO) {
                                val dao = getDatabase(context, scope).shopDao()
                                val id1 = dao.insertItem(Item(name="Banana Fiber Bag", emoji="👜", basePrice=120.0))
                                dao.insertVariant(Variant(itemId=id1, colorDesign="Red", stock=10))
                                dao.insertVariant(Variant(itemId=id1, colorDesign="Blue", stock=3))
                                dao.insertVariant(Variant(itemId=id1, colorDesign="Green", stock=8))
                                val id2 = dao.insertItem(Item(name="Keychain", emoji="🔑", basePrice=40.0))
                                dao.insertVariant(Variant(itemId=id2, colorDesign="Yellow", stock=15))
                                dao.insertVariant(Variant(itemId=id2, colorDesign="Black", stock=4))
                            }
                        }
                    }).build()
                INSTANCE = instance
                instance
            }
        }
    }
}