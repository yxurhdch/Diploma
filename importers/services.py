from __future__ import annotations

import io
from typing import BinaryIO

import yaml
from django.db import transaction

from catalog.models import Category, Product, ProductInfo, ProductParameter, Shop


class YAMLImportService:
	@classmethod
	@transaction.atomic
	def import_stream(cls, stream: BinaryIO) -> dict:
		data = yaml.safe_load(io.TextIOWrapper(stream, encoding='utf-8'))
		shop_name = data.get('shop', 'Default shop')
		shop, _ = Shop.objects.get_or_create(name=shop_name)

		categories = data.get('categories', [])
		for cat in categories:
			Category.objects.get_or_create(name=cat.get('name'))

		goods = data.get('goods', [])
		created_products = 0
		updated_infos = 0
		for g in goods:
			category, _ = Category.objects.get_or_create(name=g.get('category', ''))
			product, created = Product.objects.get_or_create(
				name=g.get('name', ''),
				category=category,
				defaults={
					'model': g.get('model', ''),
					'brand': g.get('brand', ''),
					'description': g.get('description', ''),
				}
			)
			created_products += int(created)
			pinfo, _ = ProductInfo.objects.update_or_create(
				shop=shop,
				sku=str(g.get('id')),
				defaults={
					'product': product,
					'price': g.get('price', 0),
					'price_rrc': g.get('price_rrc', 0),
					'quantity': g.get('quantity', 0),
				}
			)
			updated_infos += 1
			for param_name, param_value in (g.get('parameters') or {}).items():
				ProductParameter.objects.update_or_create(
					product=product,
					name=param_name,
					defaults={'value': str(param_value)}
				)

		return {
			'shop': shop.name,
			'products_created': created_products,
			'product_infos_upserted': updated_infos,
		}


