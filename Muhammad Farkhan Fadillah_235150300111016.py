import time
import re
from collections import Counter
import multiprocessing
import os

# --- Fungsi Pembantu (Preprocessing) ---
def clean_and_count(text_chunk):
    """
    Membersihkan teks dari tanda baca, mengubah ke huruf kecil,
    dan menghitung frekuensi kata dalam potongan teks tersebut.
    """
    # Mengambil kata-kata saja (alfanumerik) dan lowercase
    words = re.findall(r'\w+', text_chunk.lower())
    return Counter(words)

# --- Implementasi Serial ---
def run_serial(filename):
    print(f"--- Memulai Proses Serial ---")
    start_time = time.time()
    
    with open(filename, 'r', encoding='utf-8') as f:
        data = f.read()
        
    counts = clean_and_count(data)
    top_20 = counts.most_common(20)
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Waktu Serial: {duration:.4f} detik")
    return top_20, duration

# --- Implementasi Paralel ---
def run_parallel(filename):
    print(f"--- Memulai Proses Paralel ({multiprocessing.cpu_count()} CPU Cores) ---")
    start_time = time.time()
    
    # 1. Baca file
    with open(filename, 'r', encoding='utf-8') as f:
        data = f.read()
    
    # 2. Bagi data menjadi chunk sesuai jumlah CPU core
    num_processes = multiprocessing.cpu_count()
    chunk_size = len(data) // num_processes
    chunks = [data[i:i + chunk_size] for i in range(0, len(data), chunk_size)]
    
    # 3. Buat Pool proses
    with multiprocessing.Pool(processes=num_processes) as pool:
        # Map fungsi clean_and_count ke setiap chunk
        results = pool.map(clean_and_count, chunks)
    
    # 4. Gabungkan (Reduce) hasil dari setiap proses
    final_counts = Counter()
    for res in results:
        final_counts.update(res)
        
    top_20 = final_counts.most_common(20)
    
    end_time = time.time()
    duration = end_time - start_time
    
    print(f"Waktu Paralel: {duration:.4f} detik")
    return top_20, duration

if __name__ == '__main__':
    # Pastikan file data.txt ada di folder yang sama
    filename = 'data.txt' 
    
    if not os.path.exists(filename):
        print("File data.txt tidak ditemukan!")
    else:
        # Jalankan Serial
        top20_serial, time_serial = run_serial(filename)
        print("Top 20 Kata (Serial):")
        for word, count in top20_serial:
            print(f"{word}: {count}")
        print("\n" + "="*30 + "\n")

        # Jalankan Paralel
        top20_parallel, time_parallel = run_parallel(filename)
        print("Top 20 Kata (Paralel):")
        for word, count in top20_parallel:
            print(f"{word}: {count}")
            
        print("\n" + "="*30 + "\n")
        
        # Kesimpulan
        print(f"Speedup: {time_serial / time_parallel:.2f}x lebih cepat" if time_parallel < time_serial else "Data terlalu kecil untuk melihat efisiensi paralel.")