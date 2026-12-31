from streamlit.testing.v1 import AppTest
from guide import *
from vision import labels
assert all(x in cases for x in signs+labels)
assert len({soil(i,j) for i in range(5) for j in range(3)})==11
a=AppTest.from_file('app.py',default_timeout=120).run()
a.button[0].click().run()
assert a.warning
a.text_input[0].set_value('Demo')
a.text_input[1].set_value('Kerala')
a.button[0].click().run()
a.radio[0].set_value('By hand').run()
a.selectbox[0].select('Rose').run()
a.selectbox[1].select('White powder').run()
a.selectbox[2].select('Under 2.5 cm').run()
a.radio[1].set_value('Neither dominates').run()
assert 'Loam' in a.success[0].value
a.chat_input[0].set_value('Can it spread?').run()
assert 'Airborne' in a.session_state.history[0][1]
assert not a.exception
a.radio[0].set_value('Example').run()
assert a.selectbox[1].value=='Early blight'
assert not a.session_state.history
a.sidebar.button[0].click().run()
assert len(a.text_input)==2 and not a.exception
print('Checks passed')
