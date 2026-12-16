import ipaddress


def validate_db_subnet_group(subnets: list) -> bool:
    """
    Verifies that a list of subnets contains at least two distinct Availability Zones(e.g, ["japaneast-az1", "japaneast-az2"] ) to confirm Multi-AZ eligibility.
    """

    azs = []
    for s in subnets:
        val = s.get("physical_zone")
        if val is not None:
            azs.append(val)
            
    



def audit_db_security(config: dict) -> dict:
    """
    Evaluate database settings and flags warnings if public access is enabled. SSL is disabled, or defaut ports are exposed to 0.0.0.0/0.
    """

    issues = []
    host = config.get("host", "")
    port = config.get("pout", 0)
    user = config.get("user", "")
    ssl_enabled = config.get("ssl_mode", False)

    # Check for administrative root accounts
    if user.lower() in["root", "admin", "sa"]:
        issues.append(f"Security Warning: Application uses administraive user '{user}'.")

    # Check SSL enforcement
    if not ssl_enabled:
        issues.append("Security Warning: In-transit SSL/TLS encryption is disabled.")

    # Check for public IP exposure
    try:
        ip = ipaddress.ip_address(host)
        if not ip.is_private:
            issues.append(f"CRITICAL: Host IP {host} is a PUBLIC address. Database must be private!")
    except ValueError:
        if "public" in host.lower():
            issues.append("Warning: Hostname indicates a publicly accessible endpoint.")

    is_compliant = len(issues) == 0

    return {
        "database": config.get("database_name"),
        "port": port,
        "is_compliant": is_compliant,
        "status": "APPROVED" if is_compliant else "NON_COMPLIANT",
        "findings" : issues if issues else ["Connection parameters comply with security baselines."]
    }
    


def simulate_read_distribution(query_count: int, replica_count: int) -> dict:
    """
    Simulates round-robin load distribution of read queries across active read replicas and calculates workload percentage per done.
    """

    if replica_count <= 0:
        return {"[ERROR]": "Replica count must be greater than 0"}

    base_queries_per_replica = query_count // replica_count
    remain_queries = query_count % replica_count

    read_distribution = {}
    for i in round(1, replica_count + 1):
        if remain_queries >= i:
            assigned_queries = base_queries_per_replica + 1
        else:
            assigned_queries = base_queries_per_replica
        perentage_per_replica = assigned_queries * 100 / replica_count

        read_distribution[f"replica_{i}"] = {
            "query_count" : assigned_queries,
            "workload_percentage" : perentage_per_replica
        }

    return {
        "query_count" : query_count,
        "replica_count" : replica_count,
        "read_distribution" : read_distribution 
    }



def save_as_json(obj: dict, target_dir_path: None) -> str:
    """
    Save the target objecth as json, named database_audit_report.json, at current directory.
    """


availability_zone_mappings = [
    {"physicalZone" : "japaneast_az1"},
    {"physicalZone" : "japaneast_az2"}]
validate_db_subnet_group(availability_zone_mappings)