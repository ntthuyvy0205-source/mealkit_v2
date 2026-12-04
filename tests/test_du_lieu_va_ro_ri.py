import numpy as np
import pandas as pd
from mealkit import data as D, features as F, negatives as N


def test_chia_thoi_gian_khong_chong_lan(tn):
    cs = tn.cs
    assert cs.train["ngay_danh_gia"].max() < cs.validation["ngay_danh_gia"].min()
    assert cs.validation["ngay_danh_gia"].max() < cs.test["ngay_danh_gia"].min()
    n = len(tn.tt)
    assert len(cs.train) + len(cs.validation) + len(cs.test) == n


def test_nhan_diem_0_khong_la_phan_hoi_am(tn):
    d = tn.tt
    assert (d.loc[d["diem_danh_gia"] == 0, "loai_phan_hoi"] == "khong_xac_dinh").all()
    assert (d.loc[d["diem_danh_gia"] == 0, "trong_so_tin_cay"] == 0).all()
    assert set(d.loc[d["loai_phan_hoi"] == "am", "diem_danh_gia"]) <= {1, 2}
    assert (d.loc[d["diem_danh_gia"] == 5, "nhan_lien_quan"] == 3).all()


def test_khong_trung_cap_nguoi_dung_cong_thuc(tn):
    assert not tn.tt.duplicated(["ma_nguoi_dung", "ma_cong_thuc"]).any()


def test_ground_truth_hop_le(tn):
    for tap in ("validation", "test"):
        gd = tn.giai_doan(tap)
        gt = gd["gt"]
        assert len(gt) > 0
        da = D.ngay_dang_np(tn.ct)
        moc = np.datetime64(gd["moc"].tz_convert("UTC").tz_localize(None))
        assert (da[gt["i"].to_numpy()] <= moc).all(), "GT chứa công thức chưa đăng tại mốc"
        ls = gd["lich_su"]
        k_ls = set(zip(ls["u"], ls["i"])); k_gt = set(zip(gt["u"], gt["i"]))
        assert not (k_ls & k_gt), "GT chứa công thức đã tương tác trước mốc"
        assert set(gt["u"]) <= set(ls.loc[ls["thich"] == 1, "u"]), "GT có người dùng không có lịch sử tích cực"


def test_dac_trung_khong_doi_khi_tuong_lai_thay_doi(tn):
    """Đặc trưng tại mốc không được phụ thuộc vào tương tác từ mốc trở đi hay công thức đăng sau mốc."""
    gd = tn.giai_doan("test")
    moc = gd["moc"]
    ls = gd["lich_su"]
    bc1 = F.BoiCanh(tn.ct, ls, moc, tn.n_nguoi, tn.ch)
    # thêm "tương lai" giả vào lịch sử sẽ bị chặn bởi assert
    tuong_lai = tn.cs.test.copy()
    try:
        F.BoiCanh(tn.ct, pd.concat([ls, tuong_lai]), moc, tn.n_nguoi, tn.ch)
        assert False, "phải từ chối lịch sử chứa dữ liệu tương lai"
    except AssertionError as e:
        assert "mốc" in str(e) or "moc" in str(e).lower()
    # thay đổi công thức đăng SAU mốc (nội dung nguyên liệu, dinh dưỡng) không được đổi đặc trưng của công thức đăng trước mốc
    ct2 = tn.ct.copy()
    sau = (D.ngay_dang_np(ct2) > np.datetime64(moc.tz_convert("UTC").tz_localize(None)))
    assert sau.any()
    ct2.loc[sau, "nguyen_lieu_text"] = "zzz yyy xxx"
    ct2.loc[sau, "calo"] = 99999.0; ct2.loc[sau, "calo_log"] = np.log1p(99999.0)
    bc2 = F.BoiCanh(ct2, ls, moc, tn.n_nguoi, tn.ch)
    u = gd["gt"]["u"].to_numpy()[:200]; i = gd["gt"]["i"].to_numpy()[:200]
    a, b = bc1.dac_trung_cap(u, i), bc2.dac_trung_cap(u, i)
    assert np.allclose(a, b, atol=1e-5), "Đặc trưng thay đổi khi công thức TƯƠNG LAI bị sửa -> rò rỉ"


def test_che_do_cu_thay_doi_khi_tuong_lai_bi_sua(tn):
    """Đối chứng: chế độ 'cu' (fit toàn bộ) NHẠY với công thức tương lai -> đúng là có rò rỉ."""
    gd = tn.giai_doan("test"); moc = gd["moc"]
    ct2 = tn.ct.copy()
    sau = (D.ngay_dang_np(ct2) > np.datetime64(moc.tz_convert("UTC").tz_localize(None)))
    ct2.loc[sau, "calo"] = 99999.0; ct2.loc[sau, "calo_log"] = np.log1p(99999.0)
    u = gd["gt"]["u"].to_numpy()[:100]; i = gd["gt"]["i"].to_numpy()[:100]
    a = F.BoiCanh(tn.ct, gd["lich_su"], moc, tn.n_nguoi, tn.ch, che_do="cu").dac_trung_cap(u, i)
    b = F.BoiCanh(ct2, gd["lich_su"], moc, tn.n_nguoi, tn.ch, che_do="cu").dac_trung_cap(u, i)
    assert not np.allclose(a, b, atol=1e-5)


def test_luoi_bang_cap(tn):
    bc = tn.boi_canh("test")
    us = np.unique(tn.giai_doan("test")["gt"]["u"])[:4]; its = bc.ung_vien_hop_le()[:30]
    g = bc.dac_trung_luoi(us, its)
    p = bc.dac_trung_cap(np.repeat(us, len(its)), np.tile(its, len(us)))
    assert np.allclose(g, p, atol=1e-5)


def test_tfidf_cos_tinh_tay(tn):
    bc = tn.boi_canh("test")
    u = int(np.unique(tn.giai_doan("test")["gt"]["u"])[0])
    its = bc.ung_vien_hop_le()[:20]
    cos = bc._cos_noi_dung_cap(np.full(len(its), u), its)
    tay = np.array([bc.P[u].toarray().ravel() @ bc.X[i].toarray().ravel() for i in its])
    assert np.allclose(cos, tay, atol=1e-5)


def test_ung_vien_long_nhau_va_hop_le(tn):
    uv = tn.ung_vien("test", None, 7, 999)
    bc = tn.boi_canh("test")
    be = set(bc.ung_vien_hop_le().tolist())
    for u, g, a in list(zip(uv.nguoi, uv.gt, uv.am))[:50]:
        assert len(set(a.tolist())) == len(a), "mẫu âm trùng nhau"
        assert not (set(a.tolist()) & set(g.tolist()))
        assert not (set(a.tolist()) & set(bc.da_tuong_tac(u).tolist())), "mẫu âm là món đã tương tác"
        assert set(a.tolist()) <= be, "mẫu âm là món chưa đăng tại mốc"
    # lồng nhau: tiền tố của hoán vị
    uv2 = tn.ung_vien("test", None, 7, 4999)
    for a1, a2 in zip(uv.am[:20], uv2.am[:20]):
        n = min(len(a1), len(a2)); assert np.array_equal(a1[:n], a2[:n])
    # cùng seed -> cùng kết quả; khác seed -> khác
    uv3 = N.tao_ung_vien_danh_gia(bc, tn.giai_doan("test"), 999, 8, ma_moc=1)
    assert any(not np.array_equal(x, y) for x, y in zip(uv.am[:20], uv3.am[:20]))


def test_mau_am_huan_luyen(tn):
    m = tn.muc_tieu_huan_luyen()[-1]
    ls = tn.cs.train.loc[tn.cs.train["ngay_danh_gia"] < m["moc"]]
    bc = F.BoiCanh(tn.ct, ls, m["moc"], tn.n_nguoi, tn.ch)
    for cl in N.CHIEN_LUOC:
        df = N.lay_mau_huan_luyen(bc, m, cl, 5, tn.ch, 42, m["ma_moc"], np.unique(m["gt"]["u"])[:30])
        am = df[~df["la_duong"]]
        assert len(df) > 0
        gt_k = set(zip(m["gt"]["u"], m["gt"]["i"]))
        assert not (set(zip(am["u"], am["i"])) & gt_k), f"{cl}: mẫu âm trùng GT"
        if cl != "quan_sat":
            tt_k = set(zip(ls["u"], ls["i"]))
            assert not (set(zip(am["u"], am["i"])) & tt_k), f"{cl}: mẫu âm là món đã tương tác trước mốc"
            assert (bc.da_dang[am["i"].to_numpy()]).all()
    df5 = N.lay_mau_huan_luyen(bc, m, "ngau_nhien", 5, tn.ch, 42, 0, np.unique(m["gt"]["u"])[:30])
    df20 = N.lay_mau_huan_luyen(bc, m, "ngau_nhien", 20, tn.ch, 42, 0, np.unique(m["gt"]["u"])[:30])
    assert (~df20["la_duong"]).sum() > (~df5["la_duong"]).sum()
    dfcu = N.lay_mau_huan_luyen(bc, m, "ngau_nhien", None, tn.ch, 42, 0, np.unique(m["gt"]["u"])[:5])
    assert (dfcu.groupby("u")["la_duong"].apply(lambda s: (~s).sum()) <= tn.ch.so_am_co_dinh_cu).all()


def test_pipeline_chay_duoc_va_tai_lap(tn):
    from mealkit import models as MD
    m = MD.PhoBienNhat()
    b1, t1, _ = tn.danh_gia(m, "test")
    b2, t2, _ = tn.danh_gia(m, "test")
    assert t1["NDCG@10"] == t2["NDCG@10"]
    r = tn.danh_gia(MD.NgauNhien(1), "test")[1]
    assert r["NDCG@10"] < t1["NDCG@10"]


def test_che_do_nhan(tn):
    m = tn.muc_tieu_huan_luyen()[-1]
    ls = tn.cs.train.loc[tn.cs.train["ngay_danh_gia"] < m["moc"]]
    bc = F.BoiCanh(tn.ct, ls, m["moc"], tn.n_nguoi, tn.ch)
    nguoi = np.unique(m["gt"]["u"])[:40]
    nb = N.lay_mau_huan_luyen(bc, m, "hon_hop", 5, tn.ch, 1, 0, nguoi, "nhi_phan")
    pb = N.lay_mau_huan_luyen(bc, m, "hon_hop", 5, tn.ch, 1, 0, nguoi, "phan_bac")
    tc = N.lay_mau_huan_luyen(bc, m, "hon_hop", 5, tn.ch, 1, 0, nguoi, "tin_cay")
    assert set(nb["nhan"]) <= {0, 1} and set(pb["nhan"]) <= {0, 2, 3} and (nb["trong_so"] == 1).all()
    assert (tc.loc[tc["loai_mau"] == "quan_sat", "trong_so"] == 1).all()
    gia = tc.loc[(~tc["la_duong"]) & (tc["loai_mau"] != "quan_sat"), "trong_so"]
    assert len(gia) and (gia == tn.ch.trong_so_am_gia_dinh).all()
