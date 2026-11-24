from app.payslip.schemas import CreateSchema, UpdateSchema
from datetime import date
import pytest
from pydantic_core import ValidationError

def make_create_schema(**overrides) -> CreateSchema:
    defaults = {
        "date": date(2026, 1, 25),
        "honkyu": 250000,
        "noryokukyu": 0,
        "mibunkyu": 0,
        "shokuji_teate": 0,
        "kenkyuin_teate": 0,
        "tsukin_teate": 10000,
        "jutaku_teate": 0,
        "nitto_teate": 0,
        "kekkin_koujo": 0,
        "jitan_kyushutsu_teate": 0,
        "shoyo": 0,
        "shoyo_kakyu": 0,
        "tokubetsu_kakyu": 0,
        "tokushu_kinmu_teate": 0,
        "sonota_shikyu": 0,
        "kenko_hoken": 15000,
        "kosei_nenkin": 28000,
        "koyo_hoken": 1500,
        "kodomo_shienkin": 500,
        "shotoku_zei": 8000,
        "jumin_zei": 10000,
        "senyukaihi": 0,
        "shokuji_dai": 0,
        "shataku_ryo": 0,
        "ryohi": 0,
        "seimei_hoken": 0,
        "sonota_kojo": 0,
        "nencho_kabusoku": 0,
    }

    defaults.update(overrides)

    return CreateSchema(**defaults)

def test_create_fail():
    with pytest.raises(ValidationError):
        make_create_schema(ryohi=None)

def test_create(payslip_repo):
    record = payslip_repo.create(
        make_create_schema()
    )

    assert record.honkyu == 250000

def test_update(payslip_repo):
    record = payslip_repo.create(
        make_create_schema()
    )

    schema = UpdateSchema.model_validate(record)

    schema.jumin_zei = 1000000
    record = payslip_repo.update(record.id, schema)

    assert record.jumin_zei == 1000000

def test_delete(payslip_repo):
    record = payslip_repo.create(
        make_create_schema()
    )

    payslip_repo.delete(record.id)

    assert len(payslip_repo.get_all()) == 0


def test_get_yearly_total_for_tax_calculate(payslip_repo):
    # 1. 年別集計を確認できるよう複数年・複数月のデータを投入
    payslip_repo.create(make_create_schema(date=date(2025, 11, 25), honkyu=200000, tsukin_teate=10000, shotoku_zei=5000))
    payslip_repo.create(make_create_schema(date=date(2025, 12, 25), honkyu=220000, tsukin_teate=10000, shotoku_zei=6000))
    payslip_repo.create(make_create_schema(date=date(2026, 1, 25), honkyu=250000, tsukin_teate=15000, shotoku_zei=8000))

    # 2. テスト対象を実行
    result = payslip_repo.get_total_for_tax_calculate()

    # 3. 結果を検証
    assert len(result) == 2

    # 2025年分の集計チェック
    row_2025 = result[2025]
    assert row_2025.tsukin_teate == 20000
    assert row_2025.shotoku_zei == 11000
    # 社会保険料 = (15000+28000+1500+500) * 2ヶ月 = 90000
    assert row_2025.shakai_hoken_ryo == 90000

    # 2026年分の集計チェック
    row_2026 = result[2026]
    assert row_2026.tsukin_teate == 15000

