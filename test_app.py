from streamlit.testing.v1 import AppTest
from guide import cases, soil, signs
from disease_guide import all_care, plant_aliases, condition_name
from vision import labels, PV_LABELS, PV_ALIASES, supported_conditions, result, CONFIG
from visual_screen import prompts, weights
import numpy as np
assert all(x in cases for x in signs+list(prompts))
assert len(all_care)==95
assert len(supported_conditions())==37
assert all(condition_name(x.split('__')[1]) in cases for x in labels if x.split('__')[0] in plant_aliases)
assert all(condition_name(x.split('__')[1]) in cases for x in PV_LABELS)
assert weights().shape==(len(all_care)+6+len(prompts),512)
assert len({soil(i,j) for i in range(5) for j in range(3)})==11
assert not result(np.zeros(len(labels)),labels,CONFIG['temperature'],CONFIG['abstain_threshold'],'test')['accepted']
a=AppTest.from_file('app.py',default_timeout=180).run()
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
assert a.selectbox[2].value=='Early blight', [x.value for x in a.selectbox]
assert not a.session_state.history
a.selectbox[0].select('Rice · Brown spot').run()
assert a.selectbox[1].value=='Rice (paddy)'
assert a.selectbox[2].value=='Brown spot', [x.value for x in a.selectbox]
a.sidebar.button[0].click().run()
assert len(a.text_input)==2 and not a.exception
print('UI, model routing, guides, soil, chat and examples passed')
