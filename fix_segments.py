from database.connection import get_connection

conn = get_connection()
cur = conn.cursor()

# تحديث وثائق العائلات
cur.execute("UPDATE policies SET segment = 'FAMILY' WHERE name LIKE '%عائلي%'")
family_count = cur.rowcount

# تحديث وثائق المجموعات (لتأكيد)
cur.execute("UPDATE policies SET segment = 'GROUP' WHERE name LIKE '%جماعي%'")
group_count = cur.rowcount

conn.commit()
conn.close()

print(f"✅ تم تحديث {family_count} وثيقة عائلية إلى FAMILY")
print(f"✅ تم تحديث {group_count} وثيقة جماعية إلى GROUP")
