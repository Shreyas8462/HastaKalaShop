package com.hastakala.shop.ui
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
        h.b.tvLogTitle.text = "${s.emoji} ${s.itemName} (${s.colorDesign})"
        h.b.tvLogQtyPrice.text = "Qty: ${s.quantity} | ₹${s.totalAmount}"
        h.b.tvLogDate.text = df.format(Date(s.timestamp))
    }
    class DiffL : DiffUtil.ItemCallback<SaleWithDetails>() {
        override fun areItemsTheSame(o: SaleWithDetails, n: SaleWithDetails) = o.saleId == n.saleId
        override fun areContentsTheSame(o: SaleWithDetails, n: SaleWithDetails) = o == n
    }
}