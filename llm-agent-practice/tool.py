import psutil



def check_cpu():
	cpu = psutil.cpu_percent(interval=1)
	memory = psutil.virtual_memory().percent
	disk = psutil.disk_usage("/").percent

	return{
	"cpu_usage": cpu,
	"memory_usage": memory,
	"disk": disk
	}



if __name__ == "__main__":
	result = check_cpu()
	print(result)
