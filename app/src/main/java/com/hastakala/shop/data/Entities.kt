package com.hastakala.shop.data
import androidx.room.*
import android.content.Context
import androidx.sqlite.db.SupportSQLiteDatabase
import kotlinx.coroutines.*
import kotlinx.coroutines.flow.Flow

@Entity(tableName = "items")
data class Item(@PrimaryKey(autoGenerate = true) val itemId: Long = 0, val name: String, val emoji: String, val basePrice: Double)

@Entity(tableName = "variants")
data class Variant(@PrimaryKey(autoGenerate = true) val variantId: Long = 0, val itemId: Long, val colorDesign: String, var stock: Int, val minThreshold: Int = 5)

@Entity(tableName = "sale_records")
data class SaleRecord(@PrimaryKey(autoGenerate = true) val saleId: Long = 0, val variantId: Long, val quantity: Int, val totalAmount: Double, val timestamp: Long = System.currentTimeMillis())

data class ItemWithStockStatus(val itemId: Long, val name: String, val emoji: String, val hasLowStock: Boolean)
data class SaleWithDetails(val saleId: Long, val itemName: String, val emoji: String, val colorDesign: String, val quantity: Int, val totalAmount: Double, val timestamp: Long)
data class VariantWithItem(val variantId: Long, val name: String, val emoji: String, val colorDesign: String, val stock: Int, val minThreshold: Int)
data class ChartDataPoint(val label: String, val value: Float)

@Dao
interface ShopDao {
    @Insert suspend fun insertItem(item: Item): Long
    @Insert suspend fun insertVariant(variant: Variant)
    @Insert suspend fun insertSale(sale: SaleRecord)
    @Query("SELECT i.*, EXISTS(SELECT 1 FROM variants v WHERE v.itemId = i.itemId AND v.stock <= v.minThreshold) as hasLowStock FROM items i")
    fun getItemsWithStockStatus(): Flow<List<ItemWithStockStatus>>
    @Query("SELECT * FROM items WHERE itemId = :id") suspend fun getItemById(id: Long): Item
    @Query("SELECT * FROM variants WHERE itemId = :itemId") fun getVariantsByItem(itemId: Long): Flow<List<Variant>>
    @Query("UPDATE variants SET stock = stock - :qty WHERE variantId = :variantId") suspend fun decrementStock(vId: Long, qty: Int)
    @Query("SELECT v.variantId, i.name, i.emoji, v.colorDesign, v.stock, v.minThreshold FROM variants v JOIN items i ON v.itemId = i.itemId WHERE v.stock <= v.minThreshold")
    fun getLowStockVariants(): Flow<List<VariantWithItem>>
    @Query("SELECT s.saleId, i.name as itemName, i.emoji, v.colorDesign, s.quantity, s.totalAmount, s.timestamp FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId ORDER BY s.timestamp DESC")
    fun getAllSales(): Flow<List<SaleWithDetails>>
    @Query("SELECT v.colorDesign as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId GROUP BY v.colorDesign")
    suspend fun getColorSalesDistribution(): List<ChartDataPoint>
    @Query("SELECT i.name as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId WHERE s.timestamp >= :since GROUP BY i.itemId")
    suspend fun getItemSalesCount(since: Long): List<ChartDataPoint>
}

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
                                val id2 = dao.insertItem(Item(name="Keychain", emoji="🔑", basePrice=40.0))
                                dao.insertVariant(Variant(itemId=id2, colorDesign="Black", stock=2))
                            }
                        }
                    }).build()
                INSTANCE = instance
                instance
            }
        }
    }
}