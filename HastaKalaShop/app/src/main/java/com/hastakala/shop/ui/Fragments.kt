package com.hastakala.shop.ui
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
            b.itemName.text = "${item.emoji} ${item.name}"
            repo.getVariantsForItem(args.itemId).collect { vars ->
                b.variantChips.removeAllViews()
                vars.forEach { v ->
                    b.variantChips.addView(Chip(context).apply {
                        text = "${v.colorDesign} (${v.stock})"; setOnClickListener { selectedV = v }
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