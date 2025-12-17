import os


base_dir = os.path.dirname(__file__)

folders = ["config", "core", "handlers", "models", "services", "utils"]

for folder in folders:
    folder_path = os.path.join(base_dir, folder)
    init_file = os.path.join(folder_path, "__init__.py")

    if not os.path.exists(folder_path):
        print(f"❌ {folder_path} bulunamadı, atlanıyor...")
        continue

    if not os.path.exists(init_file):
        with open(init_file, "w", encoding="utf-8") as f:
            f.write(f"# {folder} package initializer\n")
        print(f"✅ {init_file} oluşturuldu.")
    else:
        print(f"⚡ {init_file} zaten var.")



