def Initialize(gametype, buff):
    buff = buff.decode()
    lines = buff.split("\n")
    for line in lines:
        line = line.strip()
        if not line:
            continue
        if line.startswith("#"):
            continue
        
        line = line.split()

        if len(line) != 2:
            return False
        
        attr = line[0]
        val = line[1]
        if not hasattr(gametype, attr):
            return False
    
        setattr(gametype, attr, val)

    required = (
        ("terrain", "char", "resource_max", "regen")
        if hasattr(gametype, "terrain")
        else ("object", "char", "resource_max")
    )
    return all(getattr(gametype, attr, None) not in (None, "") for attr in required)