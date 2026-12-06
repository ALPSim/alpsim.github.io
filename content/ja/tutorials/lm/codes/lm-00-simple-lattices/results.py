import numpy as np
import matplotlib.pyplot as plt
import pyalps

# パート 1：独自の格子と組み込み格子での最低エネルギー
for prefix in ('parm_square', 'parm_cubic'):
    for task in pyalps.loadSpectra(pyalps.getResultFiles(prefix=prefix)):
        energies = np.sort(np.concatenate([sector.y for sector in task]))
        print('%-22s E0 = %.8f' % (task[0].props['LATTICE'], energies[0]))

# パート 2a：2 つの相の 1 粒子スペクトル
plt.figure()
for task in pyalps.loadSpectra(pyalps.getResultFiles(prefix='parm_ssh_spectrum')):
    v, w = task[0].props['t0'], task[0].props['t1']
    energies = np.sort(np.concatenate([sector.y for sector in task]))
    print('v=%.1f w=%.1f  two levels closest to 0: %s' % (v, w, energies[9:11]))
    plt.plot(energies, 'o', label='v=%.1f, w=%.1f' % (v, w))
plt.xlabel('level')
plt.ylabel('single-particle energy')
plt.legend()

# パート 2b：半充填で 11 番目の粒子が入る場所
density, energy = {}, {}
for task in pyalps.loadEigenstateMeasurements(pyalps.getResultFiles(prefix='parm_ssh_edge'),
                                              ['Density', 'Energy']):
    for sector in task:
        for obs in sector:
            key = (obs.props['t0'], obs.props['t1'], int(obs.props['N_total']))
            (density if obs.props['observable'] == 'Density' else energy)[key] = obs.y[0]
plt.figure()
for v, w in ((1.0, 0.5), (0.5, 1.0)):
    added = np.array(density[v, w, 11]) - np.array(density[v, w, 10])
    print('v=%.1f w=%.1f  E(11)-E(10) = %.6f' % (v, w, energy[v, w, 11] - energy[v, w, 10]))
    print('   n(11)-n(10) on sites 0-5:', np.round(added[:6], 4))
    plt.plot(added, 'o-', label='v=%.1f, w=%.1f' % (v, w))
plt.xlabel('site')
plt.ylabel('$n_{N=11}(i) - n_{N=10}(i)$')
plt.legend()
plt.show()
