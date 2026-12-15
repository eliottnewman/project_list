import psutil



def check_cpu():
	cpu = psutil.cpu_percent(interval=1)

	return{
		"cpu_usage": cpu
	}

def check_memory():
	memory = psutil.virtual_memory().percent
	
	return{
		"memory_usage": memory
	}


def check_disk(path="/"):
	disk = psutil.disk_usage(path).percent
	
	return{
		"disk_usage": disk,
		"path": path
	}



if __name__ == "__main__":
	result = {
		"cpu": check_cpu(),
		"memory": check_memory(),
		"disk": check_disk()
	}
	print(result)
