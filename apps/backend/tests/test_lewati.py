from app.api.v1.aktivitas import InteraksiIn
from app.models import Interaksi


def test_lewati_diterima_skema_dan_basis_data():
    assert InteraksiIn(aksi="lewati").aksi == "lewati"
    aturan = [str(getattr(c, "sqltext", "")) for c in Interaksi.__table__.constraints]
    assert any("'lewati'" in a for a in aturan)
