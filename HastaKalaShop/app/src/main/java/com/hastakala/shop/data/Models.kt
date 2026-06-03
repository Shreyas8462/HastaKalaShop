package com.hastakala.shop.data
import androidx.room.*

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