package com.hastakala.shop.data
import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface ShopDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertItem(item: Item): Long
    @Insert suspend fun insertVariant(variant: Variant)
    @Insert suspend fun insertSale(sale: SaleRecord)

    @Query("""SELECT i.*, EXISTS(SELECT 1 FROM variants v WHERE v.itemId = i.itemId AND v.stock <= v.minThreshold) as hasLowStock FROM items i""")
    fun getItemsWithStockStatus(): Flow<List<ItemWithStockStatus>>

    @Query("""SELECT v.variantId, i.name, i.emoji, v.colorDesign, v.stock, v.minThreshold FROM variants v JOIN items i ON v.itemId = i.itemId WHERE v.stock <= v.minThreshold""")
    fun getLowStockVariants(): Flow<List<VariantWithItem>>

    @Query("""SELECT s.saleId, i.name as itemName, i.emoji, v.colorDesign, s.quantity, s.totalAmount, s.timestamp FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId ORDER BY s.timestamp DESC""")
    fun getAllSales(): Flow<List<SaleWithDetails>>

    @Query("SELECT * FROM items WHERE itemId = :id") suspend fun getItemById(id: Long): Item
    @Query("SELECT * FROM variants WHERE itemId = :itemId") fun getVariantsByItem(itemId: Long): Flow<List<Variant>>
    @Query("UPDATE variants SET stock = stock - :qty WHERE variantId = :variantId") suspend fun decrementStock(variantId: Long, qty: Int)

    @Query("SELECT v.colorDesign as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId GROUP BY v.colorDesign")
    suspend fun getColorSalesDistribution(): List<ChartDataPoint>
    @Query("SELECT i.name as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId WHERE s.timestamp >= :since GROUP BY i.itemId")
    suspend fun getItemSalesCount(since: Long): List<ChartDataPoint>
}