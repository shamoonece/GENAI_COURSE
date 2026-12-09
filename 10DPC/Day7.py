skill = {'python','.NET', 'GIT','SQL','PyPy', 'git'}
# print(skill)

required = {'python', 'GIT', 'jython', 'git'}

common = skill & required
# print(common)

# all = skill | required
# print(all)

# pr = skill - required
# print(pr)

# dr = skill ^ required
# print(dr)

# nr = skill.difference(required)
# print(nr)
frozen = frozenset(skill)
print(frozen)
for i in frozen:
    print(i)