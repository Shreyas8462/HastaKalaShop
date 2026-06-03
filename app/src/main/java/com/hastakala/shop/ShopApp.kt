package com.hastakala.shop
import android.app.Application
import com.hastakala.shop.data.*
import kotlinx.coroutines.*

class ShopApp : Application() {
    val database by lazy { AppDatabase.getDatabase(this, CoroutineScope(SupervisorJob())) }
    val repository by lazy { ShopRepository(database.shopDao()) }
}

class ShopRepository(private val dao: ShopDao) {
    val allItems = dao.getItemsWithStockStatus()
    val allSales = dao.getAllSales()
    val alertVariants = dao.getLowStockVariants()
    suspend fun getItemById(id: Long) = dao.getItemById(id)
    fun getVariantsForItem(itemId: Long) = dao.getVariantsByItem(itemId)
    suspend fun saveSale(vId: Long, qty: Int, amt: Double) {
        dao.insertSale(SaleRecord(variantId = vId, quantity = qty, totalAmount = amt))
        dao.decrementStock(vId, qty)
    }
    suspend fun getColorDist() = dao.getColorSalesDistribution()
}