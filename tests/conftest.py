import sys, warnings
from pathlib import Path
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
warnings.filterwarnings("ignore")


@pytest.fixture(scope="session")
def tn(tmp_path_factory):
    """ThucNghiem trên dữ liệu GIẢ nhỏ (chỉ kiểm thử mã)."""
    from mealkit.config import tao_cau_hinh
    from mealkit.pipeline import ThucNghiem
    from mealkit.synthetic import sinh_foodcom_gia
    goc = tmp_path_factory.mktemp("goc")
    sinh_foodcom_gia(goc / "Foodcom", so_cong_thuc=1500, so_nguoi=800, so_danh_gia=15000, seed=3)
    ch = tao_cau_hinh("FULL", thu_muc_goc=goc, so_lan_thu_tham_so=1, so_vong_toi_da=30, so_lan_bootstrap=200,
                      so_lan_hoan_vi=200, so_nguoi_huan_luyen_moi_moc=200, cac_seed=(1, 2))
    return ThucNghiem(ch)
