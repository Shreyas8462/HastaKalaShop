import os
import zipfile

project_name = "HastaKalaShop"
pkg = "com/hastakala/shop"

files = {
    # 1. BUILD SYSTEM
    "build.gradle": """
buildscript {
    repositories { google(); mavenCentral() }
    dependencies { classpath "androidx.navigation:navigation-safe-args-gradle-plugin:2.7.7" }
}
allprojects {
    repositories { google(); mavenCentral(); maven { url 'https://jitpack.io' } }
}
""",
    "app/build.gradle": """
plugins {
    id 'com.android.application'
    id 'org.jetbrains.kotlin.android'
    id 'kotlin-kapt'
    id 'androidx.navigation.safeargs.kotlin'
}
android {
    namespace 'com.hastakala.shop'
    compileSdk 34
    defaultConfig {
        applicationId "com.hastakala.shop"
        minSdk 26
        targetSdk 34
        versionCode 1
        versionName "1.0"
    }
    buildFeatures { viewBinding true }
    compileOptions { sourceCompatibility JavaVersion.VERSION_17; targetCompatibility JavaVersion.VERSION_17 }
    kotlinOptions { jvmTarget = '17' }
}
dependencies {
    implementation 'androidx.core:core-ktx:1.12.0'
    implementation 'androidx.appcompat:appcompat:1.6.1'
    implementation 'com.google.android.material:material:1.11.0'
    implementation 'androidx.constraintlayout:constraintlayout:2.1.4'
    implementation "androidx.navigation:navigation-fragment-ktx:2.7.7"
    implementation "androidx.navigation:navigation-ui-ktx:2.7.7"
    implementation "androidx.room:room-runtime:2.6.1"
    implementation "androidx.room:room-ktx:2.6.1"
    kapt "androidx.room:room-compiler:2.6.1"
    implementation "androidx.lifecycle:lifecycle-viewmodel-ktx:2.7.0"
    implementation "androidx.lifecycle:lifecycle-livedata-ktx:2.7.0"
    implementation 'com.github.PhilJay:MPAndroidChart:v3.1.0'
    implementation 'org.jetbrains.kotlinx:kotlinx-coroutines-android:1.7.3'
}
""",

    # 2. MANIFEST
    "app/src/main/AndroidManifest.xml": """<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android">
    <application
        android:name=".ShopApp"
        android:allowBackup="true"
        android:label="Hasta-Kala Shop"
        android:theme="@style/Theme.HastaKalaShop">
        <activity android:name=".MainActivity" android:exported="true">
            <intent-filter>
                <action android:name="android.intent.action.MAIN" />
                <category android:name="android.intent.category.LAUNCHER" />
            </intent-filter>
        </activity>
    </application>
</manifest>
""",

    # 3. DATA LAYER
    f"app/src/main/java/{pkg}/data/Models.kt": """package com.hastakala.shop.data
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
""",

    f"app/src/main/java/{pkg}/data/ShopDao.kt": """package com.hastakala.shop.data
import androidx.room.*
import kotlinx.coroutines.flow.Flow

@Dao
interface ShopDao {
    @Insert(onConflict = OnConflictStrategy.REPLACE) suspend fun insertItem(item: Item): Long
    @Insert suspend fun insertVariant(variant: Variant)
    @Insert suspend fun insertSale(sale: SaleRecord)

    @Query(\"\"\"SELECT i.*, EXISTS(SELECT 1 FROM variants v WHERE v.itemId = i.itemId AND v.stock <= v.minThreshold) as hasLowStock FROM items i\"\"\")
    fun getItemsWithStockStatus(): Flow<List<ItemWithStockStatus>>

    @Query(\"\"\"SELECT v.variantId, i.name, i.emoji, v.colorDesign, v.stock, v.minThreshold FROM variants v JOIN items i ON v.itemId = i.itemId WHERE v.stock <= v.minThreshold\"\"\")
    fun getLowStockVariants(): Flow<List<VariantWithItem>>

    @Query(\"\"\"SELECT s.saleId, i.name as itemName, i.emoji, v.colorDesign, s.quantity, s.totalAmount, s.timestamp FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId ORDER BY s.timestamp DESC\"\"\")
    fun getAllSales(): Flow<List<SaleWithDetails>>

    @Query("SELECT * FROM items WHERE itemId = :id") suspend fun getItemById(id: Long): Item
    @Query("SELECT * FROM variants WHERE itemId = :itemId") fun getVariantsByItem(itemId: Long): Flow<List<Variant>>
    @Query("UPDATE variants SET stock = stock - :qty WHERE variantId = :variantId") suspend fun decrementStock(variantId: Long, qty: Int)

    @Query("SELECT v.colorDesign as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId GROUP BY v.colorDesign")
    suspend fun getColorSalesDistribution(): List<ChartDataPoint>
    @Query("SELECT i.name as label, SUM(s.quantity) as value FROM sale_records s JOIN variants v ON s.variantId = v.variantId JOIN items i ON v.itemId = i.itemId WHERE s.timestamp >= :since GROUP BY i.itemId")
    suspend fun getItemSalesCount(since: Long): List<ChartDataPoint>
}
""",

    f"app/src/main/java/{pkg}/data/AppDatabase.kt": """package com.hastakala.shop.data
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
""",

    # 4. UI LAYER (ViewModels & Logic)
    f"app/src/main/java/{pkg}/ShopApp.kt": """package com.hastakala.shop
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
    suspend fun saveSale(variantId: Long, qty: Int, amount: Double) {
        dao.insertSale(SaleRecord(variantId = variantId, quantity = qty, totalAmount = amount))
        dao.decrementStock(variantId, qty)
    }
    suspend fun getColorDistribution() = dao.getColorSalesDistribution()
    suspend fun getItemSales(since: Long) = dao.getItemSalesCount(since)
}
""",

    f"app/src/main/java/{pkg}/ui/Adapters.kt": """package com.hastakala.shop.ui
import android.view.LayoutInflater
import android.view.ViewGroup
import androidx.core.view.isVisible
import androidx.recyclerview.widget.*
import com.hastakala.shop.data.*
import com.hastakala.shop.databinding.*
import java.text.SimpleDateFormat
import java.util.*

class ItemAdapter(private val onClick: (ItemWithStockStatus) -> Unit) : ListAdapter<ItemWithStockStatus, ItemAdapter.VH>(Diff()) {
    class VH(val b: ItemCardBinding) : RecyclerView.ViewHolder(b.root)
    override fun onCreateViewHolder(p: ViewGroup, t: Int) = VH(ItemCardBinding.inflate(LayoutInflater.from(p.context), p, false))
    override fun onBindViewHolder(h: VH, p: Int) {
        val i = getItem(p)
        h.b.tvEmoji.text = i.emoji
        h.b.tvName.text = i.name
        h.b.badgeLowStock.isVisible = i.hasLowStock
        h.b.root.setOnClickListener { onClick(i) }
    }
    class Diff : DiffUtil.ItemCallback<ItemWithStockStatus>() {
        override fun areItemsTheSame(o: ItemWithStockStatus, n: ItemWithStockStatus) = o.itemId == n.itemId
        override fun areContentsTheSame(o: ItemWithStockStatus, n: ItemWithStockStatus) = o == n
    }
}

class LogAdapter : ListAdapter<SaleWithDetails, LogAdapter.VH>(DiffL()) {
    private val df = SimpleDateFormat("dd MMM, hh:mm a", Locale.getDefault())
    class VH(val b: ItemLogBinding) : RecyclerView.ViewHolder(b.root)
    override fun onCreateViewHolder(p: ViewGroup, t: Int) = VH(ItemLogBinding.inflate(LayoutInflater.from(p.context), p, false))
    override fun onBindViewHolder(h: VH, p: Int) {
        val s = getItem(p)
        h.b.tvLogTitle.text = \"${s.emoji} ${s.itemName} (${s.colorDesign})\"
        h.b.tvLogQtyPrice.text = \"Qty: ${s.quantity} | ₹${s.totalAmount}\"
        h.b.tvLogDate.text = df.format(Date(s.timestamp))
    }
    class DiffL : DiffUtil.ItemCallback<SaleWithDetails>() {
        override fun areItemsTheSame(o: SaleWithDetails, n: SaleWithDetails) = o.saleId == n.saleId
        override fun areContentsTheSame(o: SaleWithDetails, n: SaleWithDetails) = o == n
    }
}
""",

    # 5. FRAGMENTS
    f"app/src/main/java/{pkg}/ui/Fragments.kt": """package com.hastakala.shop.ui
import android.os.Bundle
import android.view.View
import androidx.fragment.app.Fragment
import androidx.fragment.app.viewModels
import androidx.lifecycle.*
import androidx.navigation.fragment.*
import com.hastakala.shop.*
import com.hastakala.shop.data.*
import com.hastakala.shop.databinding.*
import com.google.android.material.chip.Chip
import com.github.mikephil.charting.data.*

class HomeFragment : Fragment(R.layout.fragment_home) {
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val b = FragmentHomeBinding.bind(view)
        val repo = (requireActivity().application as ShopApp).repository
        repo.allItems.asLiveData().observe(viewLifecycleOwner) { items ->
            b.recyclerView.adapter = ItemAdapter { 
                findNavController().navigate(HomeFragmentDirections.toQuickBill(it.itemId))
            }.apply { submitList(items) }
        }
    }
}

class QuickBillFragment : Fragment(R.layout.fragment_quick_bill) {
    private val args: QuickBillFragmentArgs by navArgs()
    override fun onViewCreated(view: View, savedInstanceState: Bundle?) {
        val b = FragmentQuickBillBinding.bind(view)
        val repo = (requireActivity().application as ShopApp).repository
        var selectedV: Variant? = null
        
        lifecycleScope.launchWhenStarted {
            val item = repo.getItemById(args.itemId)
            b.itemName.text = \"${item.emoji} ${item.name}\"
            repo.getVariantsForItem(args.itemId).collect { vars ->
                b.variantChips.removeAllViews()
                vars.forEach { v ->
                    b.variantChips.addView(Chip(context).apply {
                        text = \"${v.colorDesign} (${v.stock})\"; setOnClickListener { selectedV = v }
                    })
                }
            }
        }
        b.btnSave.setOnClickListener {
            selectedV?.let { v ->
                lifecycleScope.launchWhenStarted {
                    repo.saveSale(v.variantId, 1, 100.0)
                    findNavController().popBackStack()
                }
            }
        }
    }
}
""",

    # 6. LAYOUTS & RESOURCES
    "app/src/main/res/layout/fragment_home.xml": """<androidx.constraintlayout.widget.ConstraintLayout xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto" android:layout_width="match_parent" android:layout_height="match_parent" android:padding="8dp">
    <TextView android:id="@+id/title" android:layout_width="wrap_content" android:layout_height="wrap_content" android:text="Hasta-Kala" android:textSize="24sp" app:layout_constraintTop_toTopOf="parent" app:layout_constraintStart_toStartOf="parent" />
    <androidx.recyclerview.widget.RecyclerView android:id="@+id/recyclerView" android:layout_width="match_parent" android:layout_height="0dp" app:layoutManager="androidx.recyclerview.widget.GridLayoutManager" app:spanCount="2" app:layout_constraintTop_toBottomOf="@id/title" app:layout_constraintBottom_toBottomOf="parent" />
</androidx.constraintlayout.widget.ConstraintLayout>""",

    "app/src/main/res/layout/item_card.xml": """<com.google.android.material.card.MaterialCardView xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto" android:layout_width="match_parent" android:layout_height="wrap_content" android:layout_margin="8dp" app:cardCornerRadius="12dp">
    <LinearLayout android:layout_width="match_parent" android:layout_height="wrap_content" android:orientation="vertical" android:padding="16dp" android:gravity="center">
        <TextView android:id="@+id/tvEmoji" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textSize="40sp" />
        <TextView android:id="@+id/tvName" android:layout_width="wrap_content" android:layout_height="wrap_content" android:textStyle="bold" />
        <View android:id="@+id/badgeLowStock" android:layout_width="10dp" android:layout_height="10dp" android:background="#FF9800" />
    </LinearLayout>
</com.google.android.material.card.MaterialCardView>""",

    "app/src/main/res/navigation/nav_graph.xml": """<navigation xmlns:android="http://schemas.android.com/apk/res/android"
    xmlns:app="http://schemas.android.com/apk/res-auto" android:id="@+id/nav_graph" app:startDestination="@id/homeFragment">
    <fragment android:id="@+id/homeFragment" android:name="com.hastakala.shop.ui.HomeFragment">
        <action android:id="@+id/to_quickBill" app:destination="@id/quickBillFragment" />
    </fragment>
    <fragment android:id="@+id/quickBillFragment" android:name="com.hastakala.shop.ui.QuickBillFragment">
        <argument android:name="itemId" app:argType="long" />
    </fragment>
    <fragment android:id="@+id/analyticsFragment" android:name="com.hastakala.shop.ui.AnalyticsFragment" />
    <fragment android:id="@+id/alertsFragment" android:name="com.hastakala.shop.ui.AlertFragment" />
    <fragment android:id="@+id/logFragment" android:name="com.hastakala.shop.ui.LogFragment" />
</navigation>
""",
}

def build():
    if not os.path.exists(project_name): os.makedirs(project_name)
    for path, content in files.items():
        f_path = os.path.join(project_name, path)
        os.makedirs(os.path.dirname(f_path), exist_ok=True)
        with open(f_path, "w", encoding="utf-8") as f: f.write(content.strip())
    
    with zipfile.ZipFile(f"{project_name}.zip", 'w', zipfile.ZIP_DEFLATED) as z:
        for root, _, fs in os.walk(project_name):
            for file in fs:
                abs_p = os.path.join(root, file)
                rel_p = os.path.relpath(abs_p, project_name)
                z.write(abs_p, rel_p)
    print(f"DONE! {project_name}.zip is ready.")

if __name__ == "__main__": build()