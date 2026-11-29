from forecasting import forecast,regional
import pytest
def test_constant():
    r=forecast([100]*12,3);assert r['predictions']==[100]*3 and r['mae']==0
def test_short():
    with pytest.raises(ValueError):forecast([1]*7)
def test_negative():
    with pytest.raises(ValueError):forecast([1]*7+[-1])
def test_regional():
    r=regional(1,'icu_occupancy_pct');assert len(r['history'])>=8 and 'planning_demand' not in r
