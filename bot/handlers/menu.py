import os
import aiofiles
from aiogram import Router, F, Bot
from aiogram.types import CallbackQuery, Message, InlineKeyboardMarkup, InlineKeyboardButton, FSInputFile, InputMediaPhoto
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.services.menyou_api import MenyouAPI
from bot.utils.pricing import parse_double_price, encode_double_price, hamgit_pricing
from bot.utils.format import rtl
from bot.keyboards.menu import (
    get_main_menu_keyboard,
    get_category_keyboard,
    get_item_keyboard,
    get_item_detail_keyboard,
    get_edit_field_keyboard,
    get_confirm_keyboard,
    get_back_keyboard,
    get_photo_management_keyboard,
)

router = Router(name="menu")
api = MenyouAPI()


class MenuStates(StatesGroup):
    viewing_categories = State()
    viewing_items = State()
    viewing_item_detail = State()
    editing_field = State()
    confirming_delete = State()
    adding_item_name = State()
    adding_item_description = State()
    adding_item_price = State()
    adding_item_category = State()
    confirming_add = State()
    browsing_gallery = State()
    selecting_image_for_item = State()
    confirming_image_upload = State()
    editing_pricing = State()
    uploading_own_photo = State()


@router.callback_query(F.data == "menu:main")
async def back_to_main(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    await callback.message.edit_text(
        rtl(" لعنت به باربد! چیکار میتونم برات بکنم؟"),
        reply_markup=get_main_menu_keyboard()
    )


@router.callback_query(F.data == "menu:list")
async def list_categories(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    try:
        categories = await api.get_all_menus()
        print(f"DEBUG: Got {len(categories)} categories")
        await state.update_data(categories=categories)
        await callback.message.edit_text(
            rtl("📋 منو:"),
            reply_markup=get_category_keyboard(categories)
        )
        await state.set_state(MenuStates.viewing_categories)
    except Exception as e:
        print(f"ERROR in list_categories: {e}")
        await callback.answer(f"خطا: {e}", show_alert=True)


@router.callback_query(F.data.startswith("menu:list:"))
async def list_categories_page(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    page = int(callback.data.split(":")[-1])
    data = await state.get_data()
    categories = data.get("categories", [])
    await callback.message.edit_reply_markup(
        reply_markup=get_category_keyboard(categories, page)
    )


@router.callback_query(F.data.startswith("menu:category:"))
async def show_category_items(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    parts = callback.data.split(":")
    category_id = parts[2]
    page = int(parts[3]) if len(parts) > 3 else 0
    items = await api.get_menu_items(category_id)
    await state.update_data(current_category_id=category_id, current_items=items)
    category_name = next((c.get("category", c.get("name", "بدون نام")) for c in (await state.get_data()).get("categories", []) if c.get("_id", c.get("id")) == category_id), category_id)
    await callback.message.edit_text(
        rtl(f"📂 {category_name}:"),
        reply_markup=get_item_keyboard(items, category_id, page)
    )
    await state.set_state(MenuStates.viewing_items)


@router.callback_query(F.data.startswith("menu:item:"))
async def show_item_detail(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    item = await api.get_item(item_id)
    await state.update_data(current_item=item)
    
    double_price = parse_double_price(item['price'])
    if double_price:
        price_70_30, price_100 = double_price
        price_text = f"قیمت ۷۰/۳۰: {price_70_30}\nقیمت ۱۰۰٪: {price_100}"
    else:
        price_text = f"قیمت: {item['price']}"
    
    text = rtl(
        f"<b>{item['name']}</b>\n"
        f"{price_text}\n"
        f"توضیحات: {item.get('description', 'بدون توضیح')}"
    )
    await callback.message.edit_text(
        text,
        reply_markup=get_item_detail_keyboard(item_id, item["menuId"])
    )
    await state.set_state(MenuStates.viewing_item_detail)


@router.callback_query(F.data.startswith("menu:edit:"))
async def edit_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    item = await api.get_item(item_id)
    await state.update_data(editing_item_id=item_id, editing_item=item)
    await callback.message.edit_text(
        rtl("✏️ کدوم فیلدو تغییر بدم؟"),
        reply_markup=get_edit_field_keyboard(item)
    )
    await state.set_state(MenuStates.editing_field)


@router.callback_query(F.data.startswith("menu:ef:"))
async def edit_field(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    # Format: menu:ef:{item_id}:{field_alias}
    parts = callback.data.split(":")
    item_id = parts[2]
    field_alias = parts[3]
    # Reverse map alias to field name
    field_map = {"n": "name", "d": "description", "p": "price", "p70": "price_70_30", "p100": "price_100"}
    field = field_map.get(field_alias, field_alias)
    await state.update_data(editing_field=field, editing_item_id=item_id)
    field_prompts = {
        "name": "📝 اسم جدیدو وارد کن",
        "description": "📄 توضیحات جدیدو بنویس",
        "price": "💰 قیمت جدیدو وارد کن (فقط عدد)",
        "price_70_30": "💰 قیمت ۷۰/۳۰ رو وارد کن (فقط عدد)",
        "price_100": "💰 قیمت ۱۰۰ عربیکا رو وارد کن (فقط عدد)"
    }
    await callback.message.edit_text(
        rtl(field_prompts.get(field, "مقدار جدیدو وارد کن")),
        reply_markup=get_back_keyboard(f"menu:edit:{item_id}")
    )
    await state.set_state(MenuStates.editing_field)


@router.message(MenuStates.editing_field)
async def process_field_edit(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item_id = data["editing_item_id"]
    field = data["editing_field"]
    value = message.text

    if field in ("price", "price_70_30", "price_100"):
        try:
            value = int(value)
        except ValueError:
            await message.answer("فقط عدد بفرست:")
            return
    elif field == "description" and value == "-":
        value = ""

    await state.update_data(new_value=value)
    field_names = {
        "name": "اسم", 
        "description": "توضیحات", 
        "price": "قیمت",
        "price_70_30": "قیمت ۷۰/۳۰",
        "price_100": "قیمت ۱۰۰ عربیکا"
    }
    item = await api.get_item(item_id)
    
    if field in ("price_70_30", "price_100"):
        double_price = parse_double_price(item['price'])
        if double_price:
            old_70_30, old_100 = double_price
            old_value = old_70_30 if field == "price_70_30" else old_100
        else:
            old_value = item.get('price', '')
    else:
        old_value = item.get(field, "")
    
    await message.answer(
        rtl(
            f"{field_names.get(field, field)} عوض میشه:\n"
            f"قبلی: {old_value}\n"
            f"جدید: {value}\n\n"
            f"تایید؟"
        ),
        reply_markup=get_confirm_keyboard(field, item_id)
    )


@router.callback_query(F.data.startswith("menu:cef:"))
async def confirm_edit(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    # Format: menu:cef:{short_action}:{item_id}
    parts = callback.data.split(":")
    if len(parts) < 4:
        await callback.message.edit_text(rtl("❌ خطا: فرمت callback نادرست"))
        await state.clear()
        return
    short_action = parts[2]
    item_id = parts[3]
    # Reverse map short action to field name
    action_map = {"n": "name", "d": "description", "p": "price", "p70": "price_70_30", "p100": "price_100"}
    field = action_map.get(short_action, short_action)
    data = await state.get_data()
    new_value = data.get("new_value")
    if new_value is None:
        # State lost - silently return to main menu instead of error
        await callback.message.edit_text(rtl("❌ جلسه منقضی شده. لطفا دوباره تلاش کنید."),
                                         reply_markup=get_main_menu_keyboard())
        await state.clear()
        return
    item = await api.get_item(item_id)

    if field in ("price_70_30", "price_100"):
        double_price = parse_double_price(item['price'])
        if double_price:
            old_70_30, old_100 = double_price
            price_70_30 = new_value if field == "price_70_30" else old_70_30
            price_100 = new_value if field == "price_100" else old_100
            combined_price = encode_double_price(price_70_30, price_100)
        else:
            combined_price = new_value
        await api.update_item(item_id, {"price": combined_price})
    else:
        await api.update_item(item_id, {field: new_value})

    await callback.message.edit_text(
        rtl("✅ تموم شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data.startswith("menu:cnf:"))
async def cancel_edit(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    parts = callback.data.split(":")
    item_id = parts[3]
    await callback.message.edit_text(
        rtl("❌ لغو شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data.startswith("menu:delete:"))
async def confirm_delete(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    item = await api.get_item(item_id)
    await state.update_data(delete_item_id=item_id)
    await callback.message.edit_text(
        rtl(f"🗑 «{item['name']}» رو حذف کنم؟ مطمئن؟"),
        reply_markup=get_confirm_keyboard("delete", item_id)
    )
    await state.set_state(MenuStates.confirming_delete)


@router.callback_query(F.data.startswith("menu:confirm:delete:"))
async def do_delete(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    await api.delete_item(item_id)
    await callback.message.edit_text(
        rtl("✅ حذف شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data.startswith("menu:cancel:delete:"))
async def cancel_delete(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    await callback.message.edit_text(
        rtl("❌ لغو شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data == "menu:add_item")
async def start_add_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    categories = await api.get_all_menus()
    await state.update_data(categories=categories)
    builder = InlineKeyboardBuilder()
    for cat in categories:
        builder.row(InlineKeyboardButton(text=cat.get("category", cat.get("name", "بدون نام")), callback_data=f"menu:add_cat:{cat.get('_id', cat.get('id'))}"))
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:main"))
    await callback.message.edit_text(
        rtl("➕ کدوم دسته؟"),
        reply_markup=builder.as_markup()
    )
    await state.set_state(MenuStates.adding_item_category)


@router.callback_query(F.data.startswith("menu:add_cat:"))
async def add_item_category(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    category_id = callback.data.split(":")[-1]
    await state.update_data(new_item_category=category_id)
    await callback.message.edit_text(
        rtl("📝 اسم آیتم چیه؟"),
        reply_markup=get_back_keyboard("menu:add_item")
    )
    await state.set_state(MenuStates.adding_item_name)


@router.message(MenuStates.adding_item_name)
async def add_item_name(message: Message, state: FSMContext) -> None:
    await state.update_data(new_item_name=message.text)
    await message.answer(
        rtl("📄 توضیحاتش چیه؟ (یا - اگه نداره)"),
        reply_markup=get_back_keyboard("menu:add_item")
    )
    await state.set_state(MenuStates.adding_item_description)


@router.message(MenuStates.adding_item_description)
async def add_item_description(message: Message, state: FSMContext) -> None:
    desc = message.text if message.text != "-" else ""
    await state.update_data(new_item_description=desc)
    await message.answer(
        "قیمتش چقدره؟ (فقط عدد)",
        reply_markup=get_back_keyboard("menu:add_item")
    )
    await state.set_state(MenuStates.adding_item_price)


@router.message(MenuStates.adding_item_price)
async def add_item_price(message: Message, state: FSMContext) -> None:
    try:
        price = int(message.text)
    except ValueError:
        await message.answer(rtl("❌ فقط عدد بفرست:"))
        return
    await state.update_data(new_item_price=price)
    data = await state.get_data()
    cat_name = next(c.get("category", c.get("name", "بدون نام")) for c in data["categories"] if c.get("_id", c.get("id")) == data["new_item_category"])
    await message.answer(
        rtl(
            f"➕ آیتم جدید:\n"
            f"دسته: {cat_name}\n"
            f"اسم: {data['new_item_name']}\n"
            f"توضیحات: {data['new_item_description'] or 'بدون توضیح'}\n"
            f"قیمت: {price}\n\n"
            f"تایید؟"
        ),
        reply_markup=get_confirm_keyboard("add", "")
    )
    await state.set_state(MenuStates.confirming_add)


@router.callback_query(F.data == "menu:confirm:add:")
async def confirm_add_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    await api.add_item(
        menu_id=data["new_item_category"],
        name=data["new_item_name"],
        description=data["new_item_description"],
        price=data["new_item_price"]
    )
    await callback.message.edit_text(
        rtl("✅ اضافه شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data == "menu:cancel:add:")
async def cancel_add_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await callback.message.edit_text(
        rtl("❌ لغو شد."),
        reply_markup=get_back_keyboard("menu:main")
    )
    await state.clear()


@router.callback_query(F.data == "menu:pricing")
async def show_pricing(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await callback.message.edit_text("در حال دریافت قیمت‌ها از GitLab...")
    try:
        pricing = await hamgit_pricing.fetch_and_parse()
        if not pricing:
            await callback.message.edit_text(
                "هیچ قانون قیمتی یافت نشد.",
                reply_markup=get_back_keyboard("menu:main")
            )
            return
        await state.update_data(pricing_data=pricing)
        text = "قیمت سیروپ ها\n\n"
        for item, flavors in pricing.items():
            text += f"📦 {item}:\n"
            for flavor, amount in flavors.items():
                text += f"  {flavor}: +{amount}\n"
            text += "\n"
        builder = InlineKeyboardBuilder()
        for item in pricing.keys():
            builder.row(InlineKeyboardButton(text=f"✏️ {item}", callback_data=f"menu:pricing:edit:{item}"))
        builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:main"))
        await callback.message.edit_text(text, reply_markup=builder.as_markup())
    except Exception as e:
        await callback.message.edit_text(
            f"خطا: {e}",
            reply_markup=get_back_keyboard("menu:main")
        )


@router.callback_query(F.data.startswith("menu:pricing:edit:"))
async def edit_pricing_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_name = callback.data.split(":", 3)[-1]
    data = await state.get_data()
    pricing = data.get("pricing_data", {})
    flavors = pricing.get(item_name, {})
    
    text = f"ویرایش قیمت‌های: {item_name}\n\n"
    for flavor, amount in flavors.items():
        text += f"  {flavor}: +{amount}\n"
    
    builder = InlineKeyboardBuilder()
    for flavor in flavors.keys():
        builder.row(InlineKeyboardButton(text=f"{flavor}: +{flavors[flavor]}", callback_data=f"menu:pricing:flavor:{item_name}:{flavor}"))
    builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:pricing"))
    await callback.message.edit_text(text, reply_markup=builder.as_markup())
    await state.update_data(editing_pricing_item=item_name)


@router.callback_query(F.data.startswith("menu:pricing:flavor:"))
async def edit_pricing_flavor(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    parts = callback.data.split(":")
    item_name = parts[3]
    flavor = parts[4]
    data = await state.get_data()
    pricing = data.get("pricing_data", {})
    current_amount = pricing.get(item_name, {}).get(flavor, 0)
    await state.update_data(editing_flavor=flavor, editing_pricing_item=item_name)
    await callback.message.edit_text(
        f"{item_name} - {flavor}\nقیمت جدید (عدد، فعلاً +{current_amount}):",
        reply_markup=get_back_keyboard(f"menu:pricing:edit:{item_name}")
    )
    await state.set_state(MenuStates.editing_pricing)


@router.message(MenuStates.editing_pricing)
async def process_pricing_edit(message: Message, state: FSMContext) -> None:
    try:
        new_amount = int(message.text.strip())
    except ValueError:
        await message.answer("فقط عدد بفرست:")
        return
    data = await state.get_data()
    item_name = data.get("editing_pricing_item")
    flavor = data.get("editing_flavor")
    pricing = data.get("pricing_data", {})
    old_amount = pricing.get(item_name, {}).get(flavor, 0)
    pricing[item_name][flavor] = new_amount
    await state.update_data(pricing_data=pricing)
    await message.answer(
        f"{item_name} - {flavor}\nقبلی: +{old_amount}\nجدید: +{new_amount}\n\nتایید؟",
        reply_markup=get_confirm_keyboard(f"pricing_save:{item_name}", "")
    )


@router.callback_query(F.data.startswith("menu:confirm:pricing_save:"))
async def confirm_pricing_save(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    # Format: menu:confirm:pricing_save:{item_name}
    item_name = callback.data.split(":", 3)[-1]
    data = await state.get_data()
    pricing = data.get("pricing_data", {})
    if not pricing:
        await callback.message.edit_text(
            rtl("❌ خطا: داده‌های قیمت یافت نشد. لطفا دوباره تلاش کنید."),
            reply_markup=get_main_menu_keyboard()
        )
        await state.clear()
        return
    try:
        await hamgit_pricing.update_pricing(pricing)
        await callback.message.edit_text(
            rtl("✅ قیمت‌ها آپدیت و به GitLab پوش شد. Darkube در حال بیلد است..."),
            reply_markup=get_main_menu_keyboard()
        )
    except Exception as e:
        await callback.message.edit_text(
            rtl(f"❌ خطا در آپدیت: {e}"),
            reply_markup=get_main_menu_keyboard()
        )
    await state.clear()


@router.callback_query(F.data.startswith("menu:cancel:pricing_save:"))
async def cancel_pricing_save(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    item_name = data.get("editing_pricing_item")
    await callback.message.edit_text(
        rtl("❌ لغو شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


GALLERY_PATH = "data/gallery"
GALLERY_PAGE_SIZE = 10


def get_gallery_images() -> list[str]:
    if not os.path.exists(GALLERY_PATH):
        return []
    images = [f for f in os.listdir(GALLERY_PATH) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp'))]
    return sorted(images)


def get_gallery_keyboard(images: list[str], page: int = 0, page_size: int = GALLERY_PAGE_SIZE, for_item: str | None = None) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    start = page * page_size
    end = start + page_size
    for img in images[start:end]:
        callback = f"menu:gallery:select:{img}" if for_item else f"menu:gallery:view:{img}"
        builder.row(InlineKeyboardButton(text=img, callback_data=callback))
    nav = []
    if page > 0:
        nav.append(InlineKeyboardButton(text="⬅️ قبلی", callback_data=f"menu:gallery:page:{page-1}" + (f":{for_item}" if for_item else "")))
    if end < len(images):
        nav.append(InlineKeyboardButton(text="➡️ بعدی", callback_data=f"menu:gallery:page:{page+1}" + (f":{for_item}" if for_item else "")))
    if nav:
        builder.row(*nav)
    if for_item:
        builder.row(InlineKeyboardButton(text="🔙 برگرد به عقب", callback_data=f"menu:photo:{for_item}"))
    else:
        builder.row(InlineKeyboardButton(text="🔙 برگرد عقب", callback_data="menu:main"))
    return builder.as_markup()


@router.callback_query(F.data == "menu:gallery")
async def show_gallery(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    images = get_gallery_images()
    await state.update_data(gallery_images=images, gallery_for_item=None)
    await callback.message.edit_text(
        rtl(f"🖼 آرشیو عکسا ({len(images)} عکس):"),
        reply_markup=get_gallery_keyboard(images, page=0)
    )
    await state.set_state(MenuStates.browsing_gallery)


@router.callback_query(F.data.startswith("menu:gallery:view:"))
async def view_gallery_image(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    filename = callback.data.split(":", 3)[-1]
    filepath = os.path.join(GALLERY_PATH, filename)
    if os.path.exists(filepath):
        media = InputMediaPhoto(media=FSInputFile(filepath), caption=filename)
        await callback.message.edit_media(
            media=media,
            reply_markup=get_back_keyboard("menu:gallery_back")
        )


@router.callback_query(F.data.startswith("menu:gallery:select:"))
async def select_gallery_image(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    filename = callback.data.split(":", 3)[-1]
    filepath = os.path.join(GALLERY_PATH, filename)
    data = await state.get_data()
    item = data.get("gallery_item")
    item_id = data.get("gallery_for_item")
    
    if not os.path.exists(filepath) or not item:
        await callback.answer(rtl("❌ خطا: عکس یا آیتم یافت نشد"), show_alert=True)
        return
    
    await state.update_data(selected_image=filename, selected_image_path=filepath)
    media = InputMediaPhoto(media=FSInputFile(filepath), caption=rtl(f"عکس: {filename}\nبرای: {item['name']}\n\nتایید؟"))
    await callback.message.edit_media(
        media=media,
        reply_markup=get_confirm_keyboard("upload_image", item_id)
    )
    await state.set_state(MenuStates.confirming_image_upload)


@router.callback_query(F.data == "menu:gallery_back")
async def gallery_back(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    data = await state.get_data()
    for_item = data.get("gallery_for_item")
    images = get_gallery_images()
    await state.update_data(gallery_images=images, gallery_for_item=for_item)
    # Delete the photo message and send new gallery text
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        rtl(f"🖼 آرشیو عکسا ({len(images)} عکس):"),
        reply_markup=get_gallery_keyboard(images, page=0, for_item=for_item)
    )
    await state.set_state(MenuStates.browsing_gallery)


@router.callback_query(F.data.startswith("menu:gallery:page:"))
async def gallery_page(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    parts = callback.data.split(":")
    page = int(parts[3])
    for_item = parts[4] if len(parts) > 4 else None
    data = await state.get_data()
    images = data.get("gallery_images", get_gallery_images())
    await state.update_data(gallery_for_item=for_item)
    await callback.message.edit_text(
        rtl(f"🖼 آرشیو عکسا ({len(images)} عکس):"),
        reply_markup=get_gallery_keyboard(images, page=page, for_item=for_item)
    )





@router.callback_query(F.data == "menu:gallery")
async def show_gallery(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    images = get_gallery_images()
    await state.update_data(gallery_images=images, gallery_for_item=None)
    await callback.message.edit_text(
        rtl(f"🖼 آرشیو عکسا ({len(images)} عکس):"),
        reply_markup=get_gallery_keyboard(images, page=0)
    )
    await state.set_state(MenuStates.browsing_gallery)


@router.callback_query(F.data.startswith("menu:photo:"))
async def select_photo_for_item(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    item = await api.get_item(item_id)
    has_photo = bool(item.get("logoIds") and item["logoIds"][0])
    try:
        await callback.message.edit_text(
            rtl(f"🖼 مدیریت عکس «{item['name']}»:"),
            reply_markup=get_photo_management_keyboard(item_id, has_photo)
        )
    except Exception:
        pass  # Message not modified, ignore


@router.callback_query(F.data.startswith("menu:upload_own:"))
async def upload_own_photo(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    item = await api.get_item(item_id)
    await state.update_data(upload_item_id=item_id)
    await callback.message.edit_text(
        rtl(f"📤 عکس را برای «{item['name']}» ارسال کنید (عکس یا فایل):"),
        reply_markup=get_back_keyboard(f"menu:photo:{item_id}")
    )
    await state.set_state(MenuStates.uploading_own_photo)


@router.message(MenuStates.uploading_own_photo, F.photo | F.document)
async def process_own_photo(message: Message, state: FSMContext) -> None:
    data = await state.get_data()
    item_id = data.get("upload_item_id")
    
    if not item_id:
        await message.answer(rtl("❌ خطا: آیتم یافت نشد. لطفا دوباره تلاش کنید."))
        await state.clear()
        return
    
    file_id = None
    filename = None
    
    if message.photo:
        file_id = message.photo[-1].file_id
        filename = f"upload_{message.message_id}.jpg"
    elif message.document and message.document.mime_type and message.document.mime_type.startswith("image/"):
        file_id = message.document.file_id
        filename = message.document.file_name or f"upload_{message.message_id}.jpg"
    else:
        await message.answer(rtl("❌ فقط عکس یا فایل تصویری مجاز است."))
        return
    
    await message.answer(rtl("⏳ در حال آپلود عکس..."))
    
    try:
        file_bytes = await message.bot.download(file_id)
        document_id = await api.upload_image(file_bytes.read(), filename)
        await api.update_item_image(item_id, document_id)
        
        await message.answer(
            rtl("✅ عکس آپلود و ست شد."),
            reply_markup=get_main_menu_keyboard()
        )
    except Exception as e:
        await message.answer(
            rtl(f"❌ خطا در آپلود: {e}"),
            reply_markup=get_main_menu_keyboard()
        )
    await state.clear()


@router.callback_query(F.data.startswith("menu:delete_photo:"))
async def delete_photo(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    await api.update_item_image(item_id, "")  # Empty string to delete
    item = await api.get_item(item_id)
    await callback.message.edit_text(
        rtl("✅ عکس حذف شد."),
        reply_markup=get_main_menu_keyboard()
    )


@router.callback_query(F.data.startswith("menu:gallery:select:"))
async def select_gallery_image(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    filename = callback.data.split(":", 3)[-1]
    filepath = os.path.join(GALLERY_PATH, filename)
    data = await state.get_data()
    item = data.get("gallery_item")
    item_id = data.get("gallery_for_item")
    
    if not os.path.exists(filepath) or not item:
        await callback.answer(rtl("❌ خطا: عکس یا آیتم یافت نشد"), show_alert=True)
        return
    
    await state.update_data(selected_image=filename, selected_image_path=filepath)
    media = InputMediaPhoto(media=FSInputFile(filepath), caption=rtl(f"عکس: {filename}\nبرای: {item['name']}\n\nتایید؟"))
    await callback.message.edit_media(
        media=media,
        reply_markup=get_confirm_keyboard("upload_image", item_id)
    )
    await state.set_state(MenuStates.confirming_image_upload)


@router.callback_query(F.data.startswith("menu:confirm:upload_image:"))
async def confirm_upload_image(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer("در حال آپلود...")
    data = await state.get_data()
    item_id = data.get("gallery_for_item")
    filepath = data.get("selected_image_path")
    filename = data.get("selected_image")
    
    if not filepath or not os.path.exists(filepath):
        await callback.message.edit_caption(caption=rtl("❌ خطا: فایل عکس پیدا نشد"))
        await state.clear()
        return
    
    try:
        async with aiofiles.open(filepath, 'rb') as f:
            file_bytes = await f.read()
        
        document_id = await api.upload_image(file_bytes, filename)
        await api.update_item_image(item_id, document_id)
        
        # Delete the photo message and send new message with main menu
        try:
            await callback.message.delete()
        except Exception:
            pass
        await callback.message.answer(
            rtl("✅ عکس آپلود و ست شد."),
            reply_markup=get_main_menu_keyboard()
        )
    except Exception as e:
        await callback.message.answer(
            rtl(f"❌ خطا: {e}"),
            reply_markup=get_main_menu_keyboard()
        )
    await state.clear()


@router.callback_query(F.data.startswith("menu:cancel:upload_image:"))
async def cancel_upload_image(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer(
        rtl("❌ لغو شد."),
        reply_markup=get_main_menu_keyboard()
    )
    await state.clear()


@router.callback_query(F.data.startswith("menu:gallery:"))
async def show_gallery_for_item(callback: CallbackQuery, state: FSMContext) -> None:
    """Open gallery with for_item set (from photo management) - generic catch-all"""
    await callback.answer()
    item_id = callback.data.split(":")[-1]
    images = get_gallery_images()
    item = await api.get_item(item_id)
    await state.update_data(gallery_images=images, gallery_for_item=item_id, gallery_item=item)
    await callback.message.edit_text(
        rtl(f"🖼 آرشیو عکسا ({len(images)} عکس):"),
        reply_markup=get_gallery_keyboard(images, page=0, for_item=item_id)
    )
    await state.set_state(MenuStates.browsing_gallery)

