-- Dataset awal rumah dari Tabel 1 jurnal Widiyantoro et al. (2024).
-- Seed aman dijalankan berulang kali saat aplikasi mulai.
INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
SELECT 'Soreang, Bandung',4,78,78,490500000,'Data jurnal'
WHERE NOT EXISTS (SELECT 1 FROM houses WHERE source='Data jurnal');
INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
SELECT 'Bandung',3,85,90,500000000,'Data jurnal'
WHERE NOT EXISTS (SELECT 1 FROM houses WHERE source='Data jurnal' AND address='Bandung');
INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
SELECT 'Pasir Impun, Bandung',2,60,65,435000000,'Data jurnal'
WHERE NOT EXISTS (SELECT 1 FROM houses WHERE source='Data jurnal' AND address='Pasir Impun, Bandung');
INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
SELECT 'Ujung Berung, Bandung',2,50,60,400000000,'Data jurnal'
WHERE NOT EXISTS (SELECT 1 FROM houses WHERE source='Data jurnal' AND address='Ujung Berung, Bandung');
INSERT INTO houses(address,bedrooms,building_area,land_area,actual_price,source)
SELECT 'Baleendah',3,60,86,465000000,'Data jurnal'
WHERE NOT EXISTS (SELECT 1 FROM houses WHERE source='Data jurnal' AND address='Baleendah');

INSERT OR IGNORE INTO fuzzy_rules(rule_code,bedrooms_label,building_label,land_label,price_label) VALUES
('R1','sedikit','sempit','sempit','murah'),
('R2','sedikit','sempit','sedang','murah'),
('R3','sedikit','sempit','luas','murah'),
('R4','sedikit','sedang','sempit','murah'),
('R5','sedikit','sedang','sedang','mahal'),
('R6','sedikit','sedang','luas','mahal'),
('R7','sedikit','luas','sempit','murah'),
('R8','sedikit','luas','sedang','mahal'),
('R9','sedikit','luas','luas','mahal'),
('R10','banyak','sempit','sempit','murah'),
('R11','banyak','sempit','sedang','mahal'),
('R12','banyak','sempit','luas','mahal'),
('R13','banyak','sedang','sempit','mahal'),
('R14','banyak','sedang','sedang','mahal'),
('R15','banyak','sedang','luas','mahal'),
('R16','banyak','luas','sempit','mahal'),
('R17','banyak','luas','sedang','mahal'),
('R18','banyak','luas','luas','mahal');

INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Jumlah kamar','Sedikit','Linear turun','2;5','Grafik jurnal halaman 64'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Jumlah kamar' AND label_name='Sedikit');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Jumlah kamar','Banyak','Linear naik','2;5','Grafik jurnal halaman 64'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Jumlah kamar' AND label_name='Banyak');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas bangunan','Sempit','Linear turun','50;60','Grafik jurnal halaman 64'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas bangunan' AND label_name='Sempit');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas bangunan','Sedang','Trapesium','50;60;70;80','Grafik jurnal halaman 64'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas bangunan' AND label_name='Sedang');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas bangunan','Luas','Linear naik','70;80','Grafik jurnal halaman 64'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas bangunan' AND label_name='Luas');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas lahan','Sempit','Linear turun','50;60','Grafik jurnal halaman 65'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas lahan' AND label_name='Sempit');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas lahan','Sedang','Trapesium','50;60;70;80','Grafik jurnal halaman 65'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas lahan' AND label_name='Sedang');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Luas lahan','Luas','Linear naik','70;80','Grafik jurnal halaman 65'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Luas lahan' AND label_name='Luas');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Harga rumah','Murah','Monoton turun','400000000;500000000','Jurnal halaman 67 dan Modul 2'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Harga rumah' AND label_name='Murah');
INSERT INTO membership_parameters(variable_name,label_name,curve_type,parameters,source_note)
SELECT 'Harga rumah','Mahal','Monoton naik','400000000;500000000','Jurnal halaman 67 dan Modul 2'
WHERE NOT EXISTS (SELECT 1 FROM membership_parameters WHERE variable_name='Harga rumah' AND label_name='Mahal');
