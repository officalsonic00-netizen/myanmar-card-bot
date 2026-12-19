join(lines))
async def track_group_messages(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None: if not update.message or not update.effective_chat: return if update.effective_chat.type not in ("group", "supergroup"): return
chat_id = update.effective_chat.id
conn = sqlite3.connect(DB_PATH)
cur = conn.cursor()
cur.execute(
    "SELECT msg_count, active_card_id FROM spawns WHERE chat_id = ?",
    (chat_id,),
)
row = cur.fetchone()

if not row:
    msg_count, active_card_id = 1, None
    cur.execute(
        "INSERT INTO spawns (chat_id, msg_count, active_card_id, active_name) VALUES (?, 1, NULL, NULL)",
        (chat_id,),
    )
else:
    msg_count = row[0] + 1
    active_card_id = row[1]
    cur.execute(
        "UPDATE spawns SET msg_count = ? WHERE chat_id = ?",
        (msg_count, chat_id),
    )

spawned = None
if msg_count % SPAWN_EVERY_N_MESSAGES == 0 and active_card_id is None:
    cur.execute(
        "SELECT id, name, rarity FROM cards WHERE chat_id = ?",
        (chat_id,),
    )
    cards = cur.fetchall()
    if cards:
        card_id, name, rarity = random.choice(cards)
        cur.execute(
            "UPDATE spawns SET active_card_id = ?, active_name = ? WHERE chat_id = ?",
            (card_id, name, chat_id),
        )
        spawned = (name, rarity)

conn.commit()
conn.close()

if spawned:
    name, rarity = spawned
    await update.message.reply_text(
        f"Card တစ်ကောင် ပေါ်လာပြီ! ({rarity})\n`/guess <name>` နဲ့ အမြန်ဖမ်းပါ။",
        parse_mode="Markdown",
    )
def main() -> None: token = os.environ.get("BOT_TOKEN") if not token: raise RuntimeError("BOT_TOKEN environment variable is missing.")
init_db()
app = Application.builder().token(token).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("addcard", addcard))
app.add_handler(CommandHandler("guess", guess))
app.add_handler(CommandHandler("collection", collection))
app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, track_group_messages)
)

app.run_polling()
if name == "main": main()
